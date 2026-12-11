package com.ecommerce.ordenes.consenso;

/** Nodo validador en el consenso BFT. */
public class NodoConsenso {
    private final int id;
    private final boolean bizantino;

    public NodoConsenso(int id, boolean bizantino) {
        this.id = id;
        this.bizantino = bizantino;
    }

    public int getId() { return id; }
    public boolean isBizantino() { return bizantino; }

    /**
     * Voto que este nodo envía al nodo {@code destinoId}.
     * Un nodo honesto siempre vota SI (aprueba la transacción).
     * Un nodo bizantino divide a los receptores: envía SI a la mitad y NO a la otra mitad.
     */
    public String votarHacia(int destinoId, String referendo) {
        if (!bizantino) {
            return "SI";
        }
        return destinoId % 2 == 0 ? "SI" : "NO";
    }
}
