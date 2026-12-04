/**
 * Representa un proceso (nodo) dentro del sistema distribuido.
 * Cada proceso tiene un ID único, un estado y puede enviar mensajes.
 */
public class Proceso {

    private final int id;
    private boolean activo;
    private boolean esCoordinador;

    public Proceso(int id) {
        this.id = id;
        this.activo = true;        // Por defecto todos los procesos inician activos
        this.esCoordinador = false;
    }

    public int getId() {
        return id;
    }

    public boolean isActivo() {
        return activo;
    }

    public void setActivo(boolean activo) {
        this.activo = activo;
        if (!activo) {
            this.esCoordinador = false;
        }
    }

    public boolean isCoordinador() {
        return esCoordinador;
    }

    public void setCoordinador(boolean esCoordinador) {
        this.esCoordinador = esCoordinador;
    }

    /**
     * Envía un mensaje a otro proceso del sistema.
     * Un proceso inactivo no puede enviar ni recibir mensajes.
     */
    public void enviarMensaje(Proceso destino, String mensaje) {
        if (!this.activo) {
            System.out.println("[P" + id + "] INACTIVO: no puede enviar mensajes.");
            return;
        }
        if (!destino.activo) {
            System.out.println("[P" + id + " -> P" + destino.id + "] " + mensaje
                    + " | SIN RESPUESTA (destino inactivo)");
            return;
        }
        System.out.println("[P" + id + " -> P" + destino.id + "] " + mensaje);
    }

    @Override
    public String toString() {
        return "P" + id
                + " | Estado: " + (activo ? "ACTIVO" : "INACTIVO")
                + (esCoordinador ? " | COORDINADOR" : "");
    }
}
