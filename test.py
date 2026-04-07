from pyo import *
import numpy as np

s = Server().boot()

s.setInputDevice(2)  # BEHRINGER
s.setSamplingRate(192000)  # IMPORTANT: Match device!
s.setBufferSize(512)
s.start()

# Use first physical input (channel 0)
mic = Input(chnl=0)

# Test: Record and check for signal
table_size = 4096
tbl = NewTable(length=table_size / s.getSamplingRate())
rec = TableRec(mic, table=tbl).play()

def check_signal():
    rec.stop()
    audio = np.array(tbl.getTable())
    max_val = np.max(np.abs(audio))
    print(f"Max signal: {max_val}")
    
    if max_val > 0.001:
        print("✓ Signal detected!")
    else:
        print("✗ No signal - check device settings")
    
    rec.play()

pat = Pattern(check_signal, time=2).play()
s.gui(locals())
