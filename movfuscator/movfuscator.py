lookup_add = ""
for op1 in range(256):
    for op2 in range(256):
        lookup_add += str((op1 + op2) % 256) + ", "
lookup_add = lookup_add[0: -2]

lookup_andd = ""
for op1 in range(256):
    for op2 in range(256):
        lookup_andd += str((op1 & op2) & 0xFF) + ", "
lookup_andd = lookup_andd[0: -2]

lookup_orr = ""
for op1 in range(256):
    for op2 in range(256):
        lookup_orr += str((op1 | op2) & 0xFF) + ", "
lookup_orr = lookup_orr[0: -2]

lookup_nott = ""
for op in range(256):
    lookup_nott += str((~op) & 0xFF) + ", "
lookup_nott = lookup_nott[0: -2]

lookup_xor = ""
for op1 in range(256):
    for op2 in range(256):
        lookup_xor += str((op1 ^ op2) & 0xFF) + ", "
lookup_xor = lookup_xor[0: -2]

lookup_div2 = ""
for i in range(256):
    lookup_div2 += str(i // 2) + ", "
lookup_div2 = lookup_div2[0: -2]

def indent(ret):
    temp = ""
    for line in ret.split("\n"):
        temp += "   " + line + "\n"
    
    return temp




def save_registers():
    ret = ""
    ret += "movl %eax, tax\n"
    ret += "movl %ebx, tbx\n"
    ret += "movl %ecx, tcx\n"
    ret += "movl %edx, tdx\n"
    ret += "movl %esi, tsi\n"
    ret += "movl %edi, tdi\n"
    return ret

def restore_registers():
    ret = ""
    ret += "movl tax, %eax\n"
    ret += "movl tbx, %ebx\n"
    ret += "movl tcx, %ecx\n"
    ret += "movl tdx, %edx\n"
    ret += "movl tsi, %esi\n"
    ret += "movl tdi, %edi\n"
    return ret

def add(op1, op2):
    '''
    DESCRIPTION:
        Addition
        Saves result in op2

    LIMITATIONS:
        Currently does not carry

    :param op1: 32-bit
    :param op2: 32-bit
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $lookup_add, %ebx\n"

    ret += f"movl {op1}, %esi\n"
    ret += f"movl {op2}, %edi\n"

    ret += f"movl %esi, top1\n"
    ret += f"movl %edi, top2\n"

    ret += f"movl $top1, %esi\n"
    ret += f"movl $top2, %edi\n"
    
    for i in ["0", "1", "2", "3"]:
        ret += "movl $0, %eax\n"

        ret += f"movb {i}(%esi), %ah\n"
        ret += f"movb {i}(%edi), %al\n"

        ret += "movb (%ebx, %eax), %dl\n"
        ret += f"movb %dl, {i}(%edi)\n"

    ret += restore_registers()

    ret += f"movl top2, {op2}\n"

    return ret

def trlupdprogexec(op1, op2):
    '''
    DESCRIPTION:
        Trailing update program execution
        Used mainly for loops with early stop
        Will let program run as long as variable < constant
    
    :param op1: 32-bit (variable)
    :param op2: 32-bit (constant-esque)
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $eqtrash, %eax\n"
    ret += f"movl {op1}, %ebx\n"
    ret += f"movl {op2}, %ecx\n"
    ret += "movl progexec, %edx\n"

    ret += "movl $0, %esi\n"
    ret += "movl %esi, (%eax, %ebx, 4)\n"

    ret += "movl $1, %esi\n"
    ret += "movl %esi, (%eax, %ecx, 4)\n"

    ret += "movl (%eax, %ebx, 4), %eax\n"
    ret += orr("%eax", "%edx")

    ret += "movl %edx, progexec\n"

    ret += restore_registers()

    return ret

def mul(op1, op2):
    '''
    DESCRIPTION:
        Multiplication
        Saves result in %eax
    
    DEPENDENCIES:
        add, trlupdprogexec

    LIMITATIONS:
        Only supports 32-bit results
    
    :param op1: 8-bit
    :param op2: 32-bit
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $branch, %edi\n"

    ret += "movl $0, %eax\n"
    ret += "movl $topm1, %ebx\n"
    ret += "movl %ebx, (%edi, %eax, 4)\n"

    ret += "movl $1, %eax\n"
    ret += "movl $topm2, %ebx\n" 
    ret += "movl %ebx, (%edi, %eax, 4)\n"

    ret += f"movl {op2}, %ebx\n"
    ret += "movl $0, %ecx\n"
    ret += f"movl {op1}, %ecx\n"

    ret += "movl $0, %edx\n"
    ret += "movl %edx, topm1\n"


    for i in range(256):
        ret += add(f"{op2}", "%edx")

        ret += trlupdprogexec("%ecx", f"{i}")

        ret += "movl progexec, %eax\n"
        ret += "movl (%edi, %eax, 4), %esi\n"
        ret += "movl %edx, (%esi)\n" 

        ret += "movl topm1, %edx\n"
    
    ret += restore_registers()

    ret += "movl topm1, %eax\n"
    ret += "movl $0, %edx\n"

    return ret

def div(op1, op2): 
    '''
    DESCRIPTION:
        Division
        Saves result in %eax (32-bit)
    
    DEPENDENCIES:
        add, sub, trlupdprogexec

    LIMITATIONS:
        Only supports 32-bit results
    
    :param op1: operand 1
    :param op2: operand 2
    '''

    ret = ""
    ret += save_registers()
    ret += "movl $branch, %edi\n"
    ret += "movl $0, %eax\n"
    ret += "movl $topd1, %ebx\n"
    ret += "movl %ebx, (%edi, %eax, 4)\n"
    ret += "movl $1, %eax\n"
    ret += 'movl $eqtrash, %ebx\n'
    ret += 'movl %ebx, (%edi, %eax, 4)\n'

    ret += f"movl {op2}, %edx\n"
    ret += 'movl $0, %eax\n'
    ret += 'movl %eax, topd1\n'
    ret += 'movl %eax, progexec\n'


    for i in range(256):
        ret += sub(op1, "%edx")
        ret += add("$1", "rez")
        ret += "movl rez, %eax\n"
        ret += "movl %eax, topd2\n"
        ret += trlupdprogexec("%edx", "$0")

        ret += "movl progexec, %eax\n"
        ret += "movl (%edi, %eax, 4), %esi\n"
        ret += "movl topd2, %eax\n"
        ret += "movl %eax, (%esi)\n"

    ret += restore_registers()

    ret += "movl topd1, %eax\n"
    ret += "movl $0, %edx\n"

    return ret

def shl(op1, op2):
    '''
    DESCRIPTION:
        Shift left
        Saves result in %eax (32-bit)

    :param op1: shift left amount
    :param op2: operand to shift
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $branch, %edi\n"

    ret += "movl $0, %eax\n"
    ret += "movl $topm1, %ebx\n"
    ret += "movl %ebx, (%edi, %eax, 4)\n"

    ret += "movl $1, %eax\n"
    ret += "movl $topm2, %ebx\n"
    ret += "movl %ebx, (%edi, %eax, 4)\n"

    ret += "movl $0, %ecx\n"
    ret += f"movb {op1}, %cl\n"

    ret += f"movl {op2}, %edx\n"
    ret += "movl %edx, topm1\n"


    for i in range(256):
        ret += add("%edx", "%edx")

        ret += trlupdprogexec("%ecx", f"{i}")

        ret += "movl progexec, %eax\n"
        ret += "movl (%edi, %eax, 4), %esi\n"
        ret += "movl %edx, (%esi)\n" 

        ret += "movl topm1, %edx\n"
    
    ret += restore_registers()

    ret += "movl topm1, %eax\n"

    return ret

def shr(op1, op2):
    '''
    DESCRIPTION:
        Shift right
        Saves result in %eax (32-bit)
    
    DEPENDENCIES:
        trlupdprogexec
    
    :param op1: operand 1
    :param op2: operand 2
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $branch, %edi\n"

    ret += "movl $0, %eax\n"
    ret += "movl $topm1, %ebx\n"
    ret += "movl %ebx, (%edi, %eax, 4)\n"

    ret += "movl $1, %eax\n"
    ret += "movl $topm2, %ebx\n"
    ret += "movl %ebx, (%edi, %eax, 4)\n"

    ret += "movl $0, %ecx\n"
    ret += f"movb {op1}, %cl\n"

    ret += f"movl {op2}, %edx\n"
    ret += "movl %edx, topm1\n"

    for i in range(256):
        ret += "movl $lookup_div2, %ebp\n"
        for j in ["0", "1", "2", "3"]:
            ret += "movl $0, %eax\n"
            ret += f"movb {j}(%edx), %al\n"
            ret += "movb (%ebp, %eax), %al\n"
            ret += f"movb %al, {j}(%edx)\n"
        ret += trlupdprogexec("%ecx", f"{i}")


        ret +="movl progexec, %eax\n"
        ret += "movl (%edi, %eax, 4), %esi\n"
        ret += "movl %edx, (%esi)\n" 
        ret+= "movl topm1, %edx\n"
    
    ret += restore_registers()

    ret += "movl topm1, %eax\n"

    return ret

def inc(op):
    '''
    DESCRIPTION:
        Exclusive or
        Saves result in op2

    DEPENDENCIES:
        add
    
    :param op1: 32-bit operand
    '''

    ret = ""
    
    ret += add("$1", op)

    return ret

def andd(op1, op2):
    '''
    DESCRIPTION:
        And
        Saves result in op2
    
    :param op1: 32-bit operand 1
    :param op2: 32-bit operand 2
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $lookup_andd, %ebx\n"

    ret += f"movl {op1}, %esi\n"
    ret += f"movl {op2}, %edi\n"

    ret += f"movl %esi, top1\n"
    ret += f"movl %edi, top2\n"

    ret += f"movl $top1, %esi\n"
    ret += f"movl $top2, %edi\n"
    
    for i in ["0", "1", "2", "3"]:
        ret += "movl $0, %eax\n"

        ret += f"movb {i}(%esi), %ah\n"
        ret += f"movb {i}(%edi), %al\n"

        ret += "movb (%ebx, %eax), %dl\n"
        ret += f"movb %dl, {i}(%edi)\n"

    ret += restore_registers()

    if op2.startswith("%"):
        ret += f"movl top2, {op2}\n"
    elif op2.startswith("$"):
        ret += f"movl top2, %eax\n"
        ret += f"movl %eax, {op2[1:]}\n"  
    else:
        ret += f"movl top2, %eax\n"
        ret += f"movl %eax, {op2}\n" 

    return ret

def orr(op1, op2):
    '''
    DESCRIPTION:
        Or
        Saves result in op
    
    :param op1: 32-bit operand 1
    :param op2: 32-bit operand 2
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $lookup_orr, %ebx\n"

    ret += f"movl {op1}, %esi\n"
    ret += f"movl {op2}, %edi\n"

    ret += f"movl %esi, top1\n"
    ret += f"movl %edi, top2\n"

    ret += f"movl $top1, %esi\n"
    ret += f"movl $top2, %edi\n"
    
    for i in ["0", "1", "2", "3"]:
        ret += "movl $0, %eax\n"

        ret += f"movb {i}(%esi), %ah\n"
        ret += f"movb {i}(%edi), %al\n"

        ret += "movb (%ebx, %eax), %dl\n"
        ret += f"movb %dl, {i}(%edi)\n"

    ret += restore_registers()

    if op2.startswith("%"):
        ret += f"movl top2, {op2}\n"
    elif op2.startswith("$"):
        ret += f"movl top2, %eax\n"
        ret += f"movl %eax, {op2[1:]}\n"  
    else:
        ret += f"movl top2, %eax\n"
        ret += f"movl %eax, {op2}\n" 

    return ret

def nott(op):
    '''
    DESCRIPTION:
        Not
        Saves result in op
    
    :param op: 32-bit operand
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $lookup_nott, %ebx\n"

    ret += f"movl {op}, %esi\n"

    ret += f"movl %esi, top1\n"

    ret += f"movl $top1, %esi\n"
    
    for i in ["0", "1", "2", "3"]:
        ret += "movl $0, %eax\n"

        ret += f"movb {i}(%esi), %al\n"

        ret += "movb (%ebx, %eax), %dl\n"
        ret += f"movb %dl, {i}(%esi)\n"

    ret += restore_registers()

    if op.startswith("%"):
        ret += f"movl top1, {op}\n"
    elif op.startswith("$"):
        ret += f"movl top1, %eax\n"
        ret += f"movl %eax, {op[1:]}\n"  
    else:
        ret += f"movl top1, %eax\n"
        ret += f"movl %eax, {op}\n" 

    return ret

def xor(op1, op2):
    '''
    DESCRIPTION:
        Exclusive or
        Saves result in op2
    
    :param op1: 32-bit operand 1
    :param op2: 32-bit operand 2
    '''

    ret = ""

    ret += save_registers()

    ret += "movl $lookup_xor, %ebx\n"

    ret += f"movl {op1}, %esi\n"
    ret += f"movl {op2}, %edi\n"

    ret += f"movl %esi, top1\n"
    ret += f"movl %edi, top2\n"

    ret += f"movl $top1, %esi\n"
    ret += f"movl $top2, %edi\n"
    
    for i in ["0", "1", "2", "3"]:
        ret += "movl $0, %eax\n"

        ret += f"movb {i}(%esi), %ah\n"
        ret += f"movb {i}(%edi), %al\n"

        ret += "movb (%ebx, %eax), %dl\n"
        ret += f"movb %dl, {i}(%edi)\n"

    ret += restore_registers()

    if op2.startswith("%"):
        ret += f"movl top2, {op2}\n"
    elif op2.startswith("$"):
        ret += f"movl top2, %eax\n"
        ret += f"movl %eax, {op2[1:]}\n"  
    else:
        ret += f"movl top2, %eax\n"
        ret += f"movl %eax, {op2}\n" 

    return ret

def sub(op1, op2):
    '''
    DESCRIPTION:
        Subtraction
        Saves result in op2
    
    DEPENDENCIES:
        nott, inc, add
    
    :param op1: 32-bit operand 1
    :param op2: 32-bit operand 2
    '''

    ret = ""

    ret += "movl %eax, topm2\n"

    ret += f"movl {op1}, %eax\n"
    ret += "movl %eax, topm1\n"

    ret += "movl topm2, %eax\n"

    ret += nott("topm1")
    ret += inc("topm1")

    ret += add("topm1", f"{op2}")

    return ret

def dec(op):
    '''
    DESCRIPTION:
        Decrement
        Saves result in op
    
    DEPENDENCIES:
        sub
    
    :param op1: 32-bit operand
    '''

    ret = ""

    ret += sub("$1", op)

    return ret

def push(op):
    '''
    DESCRIPTION:
        Push function
    
    :param op1: register
    '''
    ret = ""
    ret += sub("$4", "%esp")
    ret += f"movl {op}, (%esp)"
    return ret

def pop(op):
    '''
    DESCRIPTION:
        Pop function
    
    :param op1: register
    '''
    ret = ""
    ret += f"movl (%esp), {op}"
    ret += add("$4", "%esp")

    return ret

def lea(op1, op2):
    '''
    DESCRIPTION:
        Load efective adress but with mov
    
    :param op1: memory
    :param op2: register
    '''

    ret = ""

    ret += f"mov ${op1}, {op2}"

    return ret

with open("in.s", "r") as assembly, open("out.s", "w") as out:
    for line in assembly.readlines():
        line = line.strip()

        if not line:
            continue
        
        if (line.split()[0] == ".text"):
            out.write(line + "\n")
        elif (line.split()[0] == ".data"):
            out.write(line + "\n")
            out.write(f"    lookup_add: .byte {lookup_add} \n") # lookup table for add
            out.write(f"    lookup_andd: .byte {lookup_andd} \n") # lookup table for and
            out.write(f"    lookup_orr: .byte {lookup_orr} \n") # lookup table for or
            out.write(f"    lookup_nott: .byte {lookup_nott} \n") # lookup table for not
            out.write(f"    lookup_xor: .byte {lookup_xor} \n") # lookup table for xor
            out.write(f"    lookup_div2: .byte {lookup_div2} \n") # lookup table for shift right

            out.write("    tax: .space 4\n") # temporary space for register eax
            out.write("    tbx: .space 4\n") # temporary space for register ebx
            out.write("    tcx: .space 4\n") # temporary space for register ecx
            out.write("    tdx: .space 4\n") # temporary space for register edx
            out.write("    tsi: .space 4\n") # temporary space for register esi
            out.write("    tdi: .space 4\n") # temporary space for register edi

            out.write("    top1: .space 4 \n") # temporary space for add func operand 1
            out.write("    top2: .space 4 \n") # temporary space for add func operand 2
            out.write("    topm1: .space 4 \n") # temporary space for mul func operand 1
            out.write("    topm2: .space 4 \n") # temporary space for mul func operand 2
            out.write("    topd1: .space 4 \n") # temporary space for mul func operand 1
            out.write("    topd2: .space 4\n") # temporary space for div func operand 2

            out.write("    progexec: .space 4 \n") # dictates program flow
            out.write("    branch: .space 8 \n") # 4 bytes of memory at ($branch, $0, 4) and 4 at ($branch, $1, 4) [obv, arg1 and arg2 in registers]
            out.write("    eqtrash: .space 1024 \n") # trash memory to be used for equality checks between LONG and BYTE at most
        elif (line.split()[0] == ".main"):
            out.write(line + "\n")
        else:
            if line.split()[0].startswith("inc"):
                args= line.split()

                out.write(indent(inc(args[1])))
            elif line.split()[0].startswith("dec"):
                args= line.split()

                out.write(indent(dec(args[1])))
            elif line.split()[0].startswith("add"):
                line = line.replace(",", " ")
                args= line.split()

                out.write(indent(add(args[1], args[2])))
            elif line.split()[0].startswith("sub"):
                line = line.replace(",", " ")
                args= line.split()

                out.write(indent(sub(args[1], args[2])))
            elif line.split()[0].startswith("mul"):
                line = line.replace(",", " ")
                args = line.split()
                op1 = args[1]
                if len(args) <= 2:
                    args.append(args[1])

                out.write(indent(mul(args[1], args[2])))
            elif line.split()[0].startswith("div"):
                line = line.replace(",", " ")
                args = line.split()
                if len(args) <= 2:
                    args.append(args[1])

                out.write(indent(div(args[1], args[2])))
            elif line.split()[0].startswith("shr"):
                line = line.replace(",", " ")
                args = line.split()

                out.write(indent(shr(args[1], args[2])))
            elif line.split()[0].startswith("shl"):
                line = line.replace(",", " ")
                args= line.split()

                out.write(indent(shl(args[1], args[2])))
            elif line.split()[0].startswith("and"):
                line = line.replace(",", " ")
                args= line.split()

                out.write(indent(andd(args[1], args[2])))
            elif line.split()[0].startswith("or"):
                line = line.replace(",", " ")
                args= line.split()

                out.write(indent(orr(args[1], args[2])))
            elif line.split()[0].startswith("not"):
                args= line.split()

                out.write(indent(nott(args[1])))
            elif line.split()[0].startswith("xor"):
                line = line.replace(",", " ")
                args= line.split()

                out.write(indent(xor(args[1], args[2])))
            elif line.split()[0].startswith("lea"):
                line = line.replace(",", " ")
                args= line.split()
                
                out.write(indent(lea(args[1], args[2])))
            elif line.split()[0].startswith("push"):
                line = line.replace(",", " ")
                args= line.split()
                
                out.write(indent(push(args[1])))
            elif line.split()[0].startswith("pop"):
                line = line.replace(",", " ")
                args= line.split()
                
                out.write(indent(pop(args[1])))
            elif line[-1] != ":":
                out.write(indent(line))
            else:
                out.write(line + "\n")