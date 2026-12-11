package com.ecommerce.ordenes.consenso;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Coordinador de consenso BFT para validar transacciones mediante intercambio cruzado de mensajes.
 * Regla: N >= 3f + 1, donde N es el número total de nodos y f el número bizantino.
 */
public class ConsensusCoordinator {

    private final List<NodoConsenso> nodos;

    public ConsensusCoordinator(int nodosTotales, int bizantinos) {
        this.nodos = new ArrayList<>();
        for (int i = 1; i <= nodosTotales; i++) {
            boolean esBizantino = i <= bizantinos;
            nodos.add(new NodoConsenso(i, esBizantino));
        }
    }

    /** Ejecuta una ronda completa de consenso BFT con intercambio cruzado de votos. */
    public ResultadoConsenso ejecutarRonda(String referendo) {
        // Matriz de votos cruzados: votosEnviados[origen][destino]
        Map<Integer, Map<Integer, String>> matrizVotos = new HashMap<>();

        // 1. Cada nodo envía su voto a cada uno de los demás nodos
        for (NodoConsenso nodoOrigen : nodos) {
            Map<Integer, String> votosHaciaDestinos = new HashMap<>();
            for (NodoConsenso nodoDestino : nodos) {
                String voto = nodoOrigen.votarHacia(nodoDestino.getId(), referendo);
                votosHaciaDestinos.put(nodoDestino.getId(), voto);
            }
            matrizVotos.put(nodoOrigen.getId(), votosHaciaDestinos);
        }

        // 2. Cada nodo recopila los votos recibidos de los demás y determina su voto por mayoría local
        Map<Integer, Map<Integer, String>> votosRecibidosPorNodo = new HashMap<>();
        Map<Integer, String> decisionPorNodo = new HashMap<>();
        int totalNodos = nodos.size();

        for (NodoConsenso nodoDestino : nodos) {
            Map<Integer, String> recibidos = new HashMap<>();
            int siCount = 0;
            int noCount = 0;

            for (NodoConsenso nodoOrigen : nodos) {
                String voto = matrizVotos.get(nodoOrigen.getId()).get(nodoDestino.getId());
                recibidos.put(nodoOrigen.getId(), voto);
                if ("SI".equals(voto)) {
                    siCount++;
                } else {
                    noCount++;
                }
            }
            votosRecibidosPorNodo.put(nodoDestino.getId(), recibidos);
            decisionPorNodo.put(nodoDestino.getId(), siCount > noCount ? "SI" : "NO");
        }

        // 3. El coordinador recopila las decisiones de los nodos honestos
        int votosSiHonestos = 0;
        int votosNoHonestos = 0;
        int totalBizantinos = 0;

        for (NodoConsenso nodo : nodos) {
            if (nodo.isBizantino()) {
                totalBizantinos++;
            } else {
                String decisionLocal = decisionPorNodo.get(nodo.getId());
                if ("SI".equals(decisionLocal)) {
                    votosSiHonestos++;
                } else {
                    votosNoHonestos++;
                }
            }
        }

        boolean aprobado = votosSiHonestos > votosNoHonestos;

        return new ResultadoConsenso(
                totalNodos,
                totalBizantinos,
                votosSiHonestos,
                votosNoHonestos,
                aprobado,
                totalNodos - totalBizantinos,
                matrizVotos,
                votosRecibidosPorNodo,
                decisionPorNodo
        );
    }

    public List<NodoConsenso> getNodos() { return new ArrayList<>(nodos); }

    /** Resultado detallado de la ronda de consenso. */
    public static record ResultadoConsenso(
            int totalNodos,
            int bizantinos,
            int votosSiHonestos,
            int votosNoHonestos,
            boolean aprobado,
            int mayoriaHonesta,
            Map<Integer, Map<Integer, String>> matrizVotosEnviados,
            Map<Integer, Map<Integer, String>> votosRecibidosPorNodo,
            Map<Integer, String> decisionPorNodo
    ) {
        // Métodos de compatibilidad con código existente
        public int votosSi() { return votosSiHonestos; }
        public int votosNo() { return votosNoHonestos; }
    }
}
