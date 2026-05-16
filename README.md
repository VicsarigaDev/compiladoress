# Hands-on 1: Virtual Machine

Simulador de maquina virtual para la materia de Compiladores.
Incluye una CPU minima con acumulador (ACC), contador de programa (PC), memoria lineal y un set de instrucciones para probar modos de direccionamiento:

- Immediate
- Direct
- Indirect

## Estructura

- `main.py`: CLI para ejecutar programas.
- `vm/machine.py`: Implementacion de la VM.
- `programs/immediate.json`: Demo de direccionamiento inmediato.
- `programs/direct.json`: Demo de direccionamiento directo.
- `programs/indirect.json`: Demo de direccionamiento indirecto.
- `programs/main_program.json`: Programa combinado (estilo animacion principal).

## Requisitos

- Python 3.10+

## Como ejecutar

Desde la carpeta del proyecto:

```bash
python main.py demos
```

Para ver traza instruccion por instruccion:

```bash
python main.py demos --trace
```

Para correr un solo programa:

```bash
python main.py run programs/immediate.json --trace
```

## Formato de programa JSON

```json
{
  "name": "Demo",
  "description": "Texto",
  "initial_memory": {"10": 7, "11": 3},
  "program": [
    {"op": "LOAD", "addr": 10},
    {"op": "ADD", "addr": 11},
    {"op": "PRINT"},
    {"op": "HALT"}
  ]
}
```

## Instrucciones soportadas

- `LOADI value`: carga literal en ACC (inmediato)
- `LOAD addr`: carga memoria[addr] en ACC (directo)
- `LOADIND ptr`: carga memoria[memoria[ptr]] en ACC (indirecto)
- `STORE addr`: guarda ACC en memoria[addr]
- `ADDI value`, `ADD addr`, `ADDIND ptr`
- `SUBI value`, `SUB addr`
- `JMP target`, `JZ target`
- `PRINT`, `NOP`, `HALT`

## Evidencia para entrega

1. Grabar video mostrando:
   - ejecucion de `python main.py demos --trace`
   - explicacion breve de cada modo de direccionamiento
2. Subir este proyecto a un repositorio publico (GitHub).
3. Compartir el enlace del repo y el enlace del video como evidencia.
