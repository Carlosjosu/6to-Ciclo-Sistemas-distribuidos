package com.ecommerce.ordenes.consenso;
import java.util.*;

public class BFTTestAudit {
    public static void runScenario(String nombre, int N, int f) {
        System.out.println("==================================================");
        System.out.println("ESCENARIO: " + nombre + " (N=" + N + ", f=" + f + ")");
        System.out.println("==================================================");
        ConsensusCoordinator c = new ConsensusCoordinator(N, f);
        ConsensusCoordinator.ResultadoConsenso r = c.ejecutarRonda("Aprobar Transacción");
        
        System.out.println("Resumen: Total nodos=" + r.totalNodos() + ", Bizantinos=" + r.bizantinos());
        System.out.println("Votos honestos (SI/NO): " + r.votosSiHonestos() + "/" + r.votosNoHonestos());
        System.out.println("Condicion N >= 3f+1: " + (N >= 3*f+1 ? "CUMPLE" : "NO CUMPLE"));
        System.out.println("Consenso alcanzado (aprobado): " + r.aprobado());
        System.out.println();
    }
    
    public static void main(String[] args) {
        runScenario("Parte 2 - Consenso Simple", 4, 0);
        runScenario("Parte 4 Escenario B", 4, 1);
        runScenario("Parte 4 Escenario C", 4, 2);
        runScenario("Parte 3 Escenario D", 7, 2);
    }
}
