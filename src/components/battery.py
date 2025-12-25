import machine

def get_voltage():
    vsys = machine.ADC(3)
    return vsys.read_u16()*3.23*3/65535