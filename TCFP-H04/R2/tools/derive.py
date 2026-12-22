from pathlib import Path
p=Path('profiles/H04-R/rtl')
t=p/'h02_timer.v'
s=t.read_text().replace('] word);','] word,output wire usable);').replace('epoch=0,','epoch=1,').replace('resetting=0','armed=0, exhausted=0').replace('wire invalid=','assign usable=ready && !exhausted && epoch!=0 && !rst;\n wire invalid=!usable||').replace('resetting<=rst;',"""if(rst) armed<=0;
  else if(usable) armed<=1;""").replace("if(!resetting) epoch<=epoch+1'b1;", """if(armed) begin
    if(&epoch) exhausted<=1;
    else epoch<=epoch+1'b1;
   end""").replace('48303201','48303401').replace('seq<=seq+','if(!(&seq)) seq<=seq+').replace("snap[3][3]<=ready","snap[3][3]<=usable")
t.write_text(s)
t=p/'tcfp_cmd_interface.v'
t.write_text(t.read_text().replace('h02_timer timer','wire usable;\n    h02_timer timer').replace('mi,mw);','mi,mw,usable);').replace("if (rx_data == 8'h4d", """if (rx_data == 8'h56 || (!usable && rx_data != CMD_READ)) begin
                            queue_word_response({24'h483404,7'b0,usable});
                        end else if (rx_data == 8'h4d"""))
