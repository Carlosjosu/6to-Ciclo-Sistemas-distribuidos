package com.ecommerce.ordenes.service;

import com.ecommerce.ordenes.dto.*;
import com.ecommerce.ordenes.entity.*;
import com.ecommerce.ordenes.messaging.EventMessage;
import com.ecommerce.ordenes.messaging.EventPublisher;
import com.ecommerce.ordenes.repository.OrdenRepository;
import com.ecommerce.ordenes.consenso.ConsensusCoordinator;
import com.ecommerce.ordenes.consenso.NodoConsenso;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Instant;
import java.util.List;

@Service
public class OrdenService {
    private static final Logger log = LoggerFactory.getLogger(OrdenService.class);
    static final String PROMO_SELL12 = "SELL12";
    private static final BigDecimal TASA_SELL12 = new BigDecimal("0.12");

    private final OrdenRepository repository;
    private final CatalogoClient catalogoClient;
    private final EventPublisher eventPublisher;

    public OrdenService(OrdenRepository repository, CatalogoClient catalogoClient,
                        EventPublisher eventPublisher) {
        this.repository = repository;
        this.catalogoClient = catalogoClient;
        this.eventPublisher = eventPublisher;
    }

    @Transactional
    public OrdenResponse crear(CrearOrdenRequest request) {
        log.info("Creando orden para userId={}, items={}", request.userId(), request.items().size());
        BigDecimal subtotal = BigDecimal.ZERO;
        Orden orden = new Orden(request.userId(), EstadoOrden.PENDIENTE, BigDecimal.ZERO);

        // Parte 2 de la guía: Introducción de consenso BFT
        // Simulamos un escenario de votación con N nodos (honestos + bizantinos).
        // Regla: N >= 3f + 1 para tolerar f fallas bizantinas.
        ConsensusCoordinator coordinator = new ConsensusCoordinator(4, 0); // 4 nodos, 0 bizantinos
        ConsensusCoordinator.ResultadoConsenso resultado = coordinator.ejecutarRonda("Aprobar Transacción");

        if (!resultado.aprobado()) {
            log.warn("Consenso rechazado: votos SI={}, votos NO={}, nodos={}, bizantinos={}",
                    resultado.votosSi(), resultado.votosNo(), resultado.totalNodos(), resultado.bizantinos());
            throw new OrdenValidationException("Consenso fallido: los nodos no pudieron aprobar la transacción.");
        }
        log.info("Consenso alcanzado: {} nodos, {} mayoría honesta, decisión SI",
                resultado.totalNodos(), resultado.mayoriaHonesta());

        // Parte 3: Ahora sí, validamos contra el catálogo usando el resultado del consenso.
        for (OrdenItemRequest item : request.items()) {
            // Simulación: si el consenso aprobó, proseguimos con validación normal
            CatalogoValidationResponse validation = catalogoClient.validar(item.productoId(),
                    new CatalogoValidationRequest(item.precioEsperado(), item.cantidad(), true));
            if (!validation.valido() || validation.precio() == null
                    || validation.precio().compareTo(item.precioEsperado()) != 0) {
                log.warn("Validacion rechazada para productoId={}, userId={}, detalle={}",
                        item.productoId(), request.userId(), validation.detalle());
                throw new OrdenValidationException(motivo(validation, item));
            }
            subtotal = subtotal.add(validation.precio().multiply(BigDecimal.valueOf(item.cantidad())));
            orden.agregarItem(new OrdenItem(item.productoId(), item.cantidad(), validation.precio()));
        }
        // El descuento lo calcula el servidor: la factura del frontend debe coincidir con este total
        BigDecimal descuento = descuentoPara(request.promo(), subtotal);
        BigDecimal total = subtotal.subtract(descuento);
        orden.fijarImportes(descuento, total);
        orden = repository.save(orden);
        log.info("Orden persistida: ordenId={}, userId={}, total={}, estado={}",
                orden.getId(), orden.getUserId(), orden.getTotal(), orden.getEstado());
        eventPublisher.publicar("orden.creada",
                new EventMessage("orden.creada", orden.getId().toString(), orden.getUserId(), orden.getTotal(), Instant.now(), orden.getItems().stream().map(i -> new EventMessage.Item(i.getProductoId(), i.getCantidad())).toList()));
        return OrdenResponse.from(orden);
    }

    @Transactional(readOnly = true)
    public List<OrdenResponse> listarPorUsuario(Long userId) {
        return repository.findByUserIdOrderByFechaCreacionDescIdDesc(userId).stream()
                .map(OrdenResponse::from)
                .toList();
    }

    @Transactional
    public void actualizarEstado(Long ordenId, EstadoOrden estado, String motivo) {
        Orden orden = repository.findById(ordenId)
                .orElseThrow(() -> new OrdenValidationException("Orden no encontrada: " + ordenId));
        orden.cambiarEstado(estado, motivo);
        log.info("Estado actualizado: ordenId={}, estado={}, motivo={}", ordenId, estado, motivo);
    }

    // Usa el detalle que devuelve ms-catalogo (p. ej. "Stock insuficiente") en vez de un mensaje genérico
    private String motivo(CatalogoValidationResponse validation, OrdenItemRequest item) {
        String detalle = validation.detalle() == null || validation.detalle().isBlank()
                ? "Precio inválido" : validation.detalle();
        return detalle + " (producto " + item.productoId() + ")";
    }

    private BigDecimal descuentoPara(String promo, BigDecimal subtotal) {
        if (promo == null || promo.isBlank()) {
            return BigDecimal.ZERO.setScale(2);
        }
        if (!PROMO_SELL12.equalsIgnoreCase(promo.trim())) {
            throw new OrdenValidationException("Código de promoción no válido: " + promo);
        }
        return subtotal.multiply(TASA_SELL12).setScale(2, RoundingMode.HALF_UP);
    }
}
