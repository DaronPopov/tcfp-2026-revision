import cocotb
from cocotb.triggers import Timer, ReadOnly
from pathlib import Path
@cocotb.test()
async def sample(dut):
    root=Path(__file__).resolve().parents[1]/'fixtures'
    for line,row in zip((root/'input.txt').read_text().splitlines(),(root/'output.txt').read_text().splitlines(),strict=True):
        index,*xs=map(int,line.split())
        dut.clk.value=0
        names='rst start tanh_enable phase_n phase_s phase_e phase_w weight_n weight_s weight_e weight_w'
        for name,x in zip(names.split(),xs,strict=True):
            getattr(dut,name).value=x
        await Timer(2,unit='ns')
        dut.clk.value=1
        await ReadOnly()
        assert [index,dut.coupling_accum.value.to_signed(),int(dut.done.value)]==list(map(int,row.split()))
        await Timer(2,unit='ns')
if __name__=='__main__':
    from cocotb_tools.runner import get_runner
    import tempfile
    path=Path('../NER-04/rtl').resolve()
    src=[path/f for f in ['core/tcfp_coupling_unit.v','math/q16_16_adder.v','math/q16_16_multiplier_pipe.v']]
    r=get_runner('icarus')
    b=tempfile.mkdtemp()
    top='tcfp_coupling_unit'
    r.build(sources=src,hdl_toplevel=top,parameters={'SOURCE_TANH':1},build_dir=b,timescale=('1ns','1ps'))
    r.test(hdl_toplevel=top,test_module='phase',build_dir=b)
