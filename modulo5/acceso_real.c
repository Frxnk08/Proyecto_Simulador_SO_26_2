/*
 * Modulo 5 (Semana 11) - acceso_real.c
 * Caso: CocinaPeru Express (SO-Sim)
 * Consulta directamente al kernel de Linux los permisos octales reales (stat)
 * y los derechos efectivos de lectura/escritura (access) para una o mas rutas.
 */

#include <stdio.h>     /* Entrada/salida estandar (printf, fprintf, perror) */
#include <sys/stat.h>  /* Estructura struct stat y llamada al sistema stat() */
#include <unistd.h>    /* Llamada POSIX access() y banderas R_OK / W_OK */

int main(int argc, char *argv[])
{
    int i, fallo = 0;
    struct stat st;

    /* Validacion de argumentos: requiere al menos una ruta de archivo */
    if (argc < 2) {
        fprintf(stderr, "Uso: %s ruta [ruta ...]\n", argv[0]);
        return 1;
    }

    /* Iteracion sobre cada ruta recibida por linea de comandos */
    for (i = 1; i < argc; i++) {
        /* stat() consulta los metadatos del inodo real en el kernel */
        if (stat(argv[i], &st) != 0) {
            perror(argv[i]);
            fallo = 1;
            continue;
        }

        /*
         * Se extrae la mascara de 9 bits (st_mode & 0777) en formato octal (%o)
         * y se verifica con access() si el usuario efectivo actual tiene permiso
         * real de lectura (R_OK) y escritura (W_OK) en el sistema operativo.
         */
        printf("%s %o %s %s\n", argv[i], (unsigned)(st.st_mode & 0777),
               access(argv[i], R_OK) == 0 ? "SI" : "NO",
               access(argv[i], W_OK) == 0 ? "SI" : "NO");
    }

    return fallo;
}
