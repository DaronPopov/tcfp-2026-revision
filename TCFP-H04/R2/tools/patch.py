from pathlib import Path
b=Path('profiles/H04-R2/rtl')
p=b/'h01.v'
p.write_text(p.read_text().replace(' wire rst=!settle[18];',""" // Keep the session initializer active for 128 clock edges after lock.
 // A button reset must not reinitialize the generation.
 reg [7:0] lock_age=0;
 always @(posedge clk)
   if(!good[1]) lock_age<=0;
   else if(!lock_age[7]) lock_age<=lock_age+1'b1;
 wire rst=!settle[18];""").replace('u_cmd (.taps','u_cmd (.boot(!lock_age[7]),.taps'))
p=b/'tcfp_cmd_interface.v'
p.write_text(p.read_text().replace('input wire fire,','input wire fire, input wire boot,').replace('status_d,generation_d);','status_d,generation_d,boot);').replace("24'h483404","24'h483405"))
p=b/'h02_timer.v'
p.write_text(p.read_text().replace('generation);','generation,input wire boot);').replace('if(armed) begin',"""if(boot) begin
    epoch<=1;
    exhausted<=0;
   end else if(armed) begin""").replace('48303401','48303402').replace("8'hd1","8'hd2"))
