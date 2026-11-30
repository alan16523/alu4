# ALU-4: paquete para Tiny Tapeout GF (tile C)

ALU de 4 bits con ocho operaciones, cuatro banderas y el resultado en hexadecimal en el display.
Es el ejercicio del bootcamp, terminado y probado. Su función en el portafolio es que exista un
envío válido desde el primer día: es el diseño más pequeño y el de menor riesgo.

Si el equipo ya tiene su propio ejercicio con GDS en verde, puede enviar ese y dejar este de respaldo.

## Qué trae

| Archivo | Va en el repositorio como | Qué es |
|---|---|---|
| `src/project.v` | `src/project.v` | RTL en Verilog, un solo módulo |
| `src/config.json` | `src/config.json` | Configuración de la plantilla; solo cambia `CLOCK_PERIOD` de 20 a 100 ns |
| `info.yaml` | `info.yaml` | Título, reloj de 32768 Hz, 1x1, nombres de pines |
| `docs/info.md` | `docs/info.md` | Documentación pública, en inglés |
| `test/test.py` | `test/test.py` | 4 pruebas cocotb; una recorre las 2,048 combinaciones de entrada |
| `test/tb.v` | `test/tb.v` | Banco de pruebas; guarda solo las señales de los pines |

`test/Makefile` y `test/requirements.txt` son los de la plantilla, sin cambios.

## Pasos

1. Crea un repositorio público con **Use this template** desde
   https://github.com/TinyTapeout/ttgf-verilog-template
2. En **Settings → Pages → Source** elige **GitHub Actions**.
3. Sustituye los archivos de la tabla por los de este paquete.
4. Cambia el nombre del módulo por uno único que incluya tu usuario de GitHub. Aparece en cuatro
   archivos: `src/project.v`, `test/tb.v`, `info.yaml` y `docs/info.md`. En Linux o macOS:

   ```
   grep -rl tt_um_utcj_alu4 . | xargs sed -i 's/tt_um_utcj_alu4/tt_um_TUUSUARIO_alu4/g'
   ```

5. Pon el nombre de tu equipo en `author` (info.yaml) y en la cabecera de `project.v`.
6. Haz commit. En la pestaña **Actions** deben quedar en verde `test`, `docs` y `gds`.

## Personalizarlo

El modo `NAME` deletrea `U`, `t`, `C`, `J`. Para cambiar las letras edita los cuatro patrones del
bloque `letter` en `project.v` (un bit por segmento, orden `gfedcba`) y la cadena `"UtCJUtCJ"` y el
diccionario `LETTERS` en `test/test.py`.

## Qué revisar en Actions

- `test`: 4 pruebas, todas PASS (segundos).
- `gds` → `gl_test`: las mismas 4 pruebas, todas PASS.
- `gds` → resumen de síntesis: 25 flip-flops.
- `gds` → utilización: del orden de 15 %.
- `gds` → `precheck`: verde.

## Correrlo en tu computadora

```
sudo apt-get install iverilog
pip install cocotb==2.1.0 pytest
cd test && make
```

## Resultados obtenidos antes de entregar (25-nov-2026)

- Verilator `--lint-only -Wall -Wno-DECLFILENAME`: sin avisos.
- cocotb 2.1 + Icarus sobre el RTL: 4 de 4 pruebas.
- Ocho mutantes (un error deliberado cada uno) hacen fallar al menos una prueba.
- Síntesis con Yosys 0.71 sobre `gf180mcu_fd_sc_mcu7t5v0` a 3.3 V: 184 celdas, 25 flip-flops,
  4,592 µm² (8.8 % del núcleo de un tile 1x1).
- Simulación a nivel de compuertas de esa síntesis: 4 de 4.
- Flujo físico local, equivalente al oficial pero no idéntico (OpenLane 1 con el PDK gf180mcuC en
  lugar de LibreLane 3.0.14 con gf180mcuD): GDS completo en el tile 1x1. 25 flip-flops, 237 celdas
  funcionales, 13.0 % de utilización, 0 violaciones de ruteo, 0 de DRC (Magic y las reglas de GF en
  KLayout), LVS limpio, 0 antenas. Holgura de setup de +68.4 ns o más y de hold de +0.19 ns o más.
  Diez pines de salida pasan el límite de slew (3.70 ns contra 3.00) solo en la esquina lenta: la
  plantilla pide no poner buffers en las salidas. LibreLane lo reporta como aviso.
- Simulación de compuertas del netlist final de ese flujo: 4 de 4.
- **El GDS que se fabrica lo genera GitHub Actions.** El flujo local no sustituye al oficial.

Licencia: Apache-2.0, igual que la plantilla.
