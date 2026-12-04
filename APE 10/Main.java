import java.util.ArrayList;
import java.util.List;

/**
 * Parte 3 - Simulación de falla del coordinador (Algoritmo Bully).
 */
public class Main {
    public static void main(String[] args) {
        List<Proceso> procesos = new ArrayList<>();
        for (int i = 1; i <= 5; i++) procesos.add(new Proceso(i));

        Proceso p5 = procesos.get(4);
        p5.setCoordinador(true);

        System.out.println("=== SISTEMA INICIAL ===");
        procesos.forEach(System.out::println);

        // 1. Simular falla de P5
        System.out.println("\n--- FALLA: P5 (Coordinador) se desconecta ---");
        p5.setActivo(false);

        // 2. P2 detecta la falla
        System.out.println("\n--- P2 detecta falla al intentar comunicarse con P5 ---");
        Proceso p2 = procesos.get(1);
        p2.enviarMensaje(p5, "Hola coordinador, ¿estás ahí?");

        // 3. Iniciar elección (Algoritmo Bully desde P2)
        iniciarEleccion(procesos, p2);
    }

    public static void iniciarEleccion(List<Proceso> procesos, Proceso iniciador) {
        System.out.println("\n--- Inicia Algoritmo Bully desde P" + iniciador.getId() + " ---");
        for (Proceso p : procesos) {
            if (p.getId() > iniciador.getId() && p.isActivo()) {
                System.out.println("[P" + iniciador.getId() + " -> P" + p.getId() + "] ELECTION");
            }
        }
    }
}
