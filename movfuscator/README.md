# MOVFUSCATOR

**MOVFUSCATOR** is a Python-based assembly obfuscation tool inspired by the core concepts from Christopher Domas's "The movfuscator" presentation. This project reads a standard assembly file line-by-line and replaces specific instructions with functionally equivalent code using *only* `mov` instructions. 

## Key Features

*   **Extensive Instruction Support:** Successfully reproduces the functionality of multiple x86 instructions exclusively through `mov` operations. Supported instructions include: `inc`, `dec`, `add`, `sub`, `mul`, `div`, `and`, `or`, `not`, `xor`, `shr`, `shl`, `lea`, `push`, and `pop`.
*   **8-Bit Lookup Tables:** For elementary operations like `add`, `and`, `or`, `not`, and `xor`, the tool generates and utilizes pre-calculated 8-bit lookup tables (e.g., `lookup_add`, `lookup_andd`, `lookup_xor`) to compute results byte-by-byte without using traditional ALUs.
*   **Simulated Control Flow:** For more complex operations like multiplication (`mul`) and division (`div`), the script introduces a `trlupdprogexec` (trailing update program execution) function. This acts as a simulated loop that writes to "real" memory while a counter condition is met, and safely redirects writes to "trash" or "false" memory locations once the condition fails.
*   **Shift & Increment Handlers:** Bitwise shifts (`shr` and `shl`) leverage the simulated looping mechanism to repeatedly multiply or divide by 2. Increments (`inc`) and decrements (`dec`) are simply mapped to the `add` and `sub` logic using a constant argument of 1.
*   **Selective Obfuscation:** To maintain practical program flow, standard control instructions are intentionally left unobfuscated. These include `cmp`, `call`, jumps (`jle`, `jeq`, etc.), and `loop`.

## How to Use

The obfuscator uses a simple file I/O system, looking for an input file named `in.s` in the active directory. 
1. Place your target assembly code into `in.s`.
2. Run the `movfuscator.py` script.
3. The program will strip and parse the file line-by-line, apply the movfuscation logic, and generate the obfuscated assembly in an `out.s` file.

## Project Structure

*   **`movfuscator.py`**: The main Python script housing the generation of lookup tables and the core replacement logic for each instruction.
*   **`ins/`**: A testing directory containing example files (e.g., `in.2.s` containing standard assembly, and `out.2.s` containing the resulting movfuscated output).

## Authors
*   **Gaitur Ruslan** (143)
*   **Ursu Arsenie** (144)

## References
*   **Christopher Domas, The movfuscator:** [Watch on YouTube](https://www.youtube.com/watch?v=hsNDLVUzYEs)