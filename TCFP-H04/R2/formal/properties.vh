// Embedded in a disposable copy of the monitor for the bounded check.
reg [1:0] f_history = 0;
always @(posedge clk) begin
 f_history <= {f_history[0],1'b1};
 if(!f_history[0]) assume(rst);
 if(f_history[0]) begin
  if($past(rst)) begin
   assert(tick==0 && seq==0 && !active && !prev && snap[3]==0);
  end else begin
   assert(tick==$past(tick)+64'd1);
   if($past(run && !prev && ! (&seq))) assert(seq==$past(seq)+32'd1);
   else assert(seq==$past(seq));
   if($past(run && prev && issue && !active && !done)) assert(active && start==$past(tick[7:0]));
   if($past(run && prev && done)) assert(last==$past(tick) && !active);
   if($past(!run && prev)) begin
    assert(snap[2]==$past(seq));
    assert(snap[3][0]==!$past(invalid));
    assert(snap[3][1]==$past(invalid));
    assert({snap[4],snap[5],snap[6],snap[7]}==$past({first,last}));
   end else begin
    assert(snap[2]==$past(snap[2]));
    assert({snap[4],snap[5],snap[6],snap[7]}==$past({snap[4],snap[5],snap[6],snap[7]}));
   end
  end
 end
end
always @(posedge clk) if(f_history[0]) begin
 assert(!usable || (!rst && ready && epoch!=0 && !exhausted));
 if($past(rst && boot)) assert(epoch==1 && !exhausted); else if($past(rst && armed && !(&epoch))) assert(epoch==$past(epoch)+1);
 else assert(epoch==$past(epoch));
 if($past(!rst && !ready)) assert(delay_count==$past(delay_count)+1);
 if(snap[3][0]) assert(snap[1]!=0 && snap[2]!=0);
end
