// Arbitrary starting flops. Check every possible single transition.
reg sampled=0;
always @(posedge clk) begin
 sampled<=1;
 if(sampled) begin
  if($past(rst)) begin
   assert(!admitted && delay_count==0 && seq==0 && !snap[3][0]);
  end else begin
   if($past(delay_count<10039)) assert(delay_count==$past(delay_count)+1);
   if($past(ready)) assert(ready);
   if($past(run&&!prev&&(&seq))) assert(bad && (&seq));
   if($past(delay_count==37 && (&epoch))) assert(exhausted);
   if($past(!run && prev)) begin
    assert(snap[3][0]==!$past(invalid));
    assert(snap[2]==$past(seq) && snap[1]==$past(epoch));
    assert({snap[4],snap[5],snap[6],snap[7]}==$past({first,last}));
   end
   if($past(run && prev && done && mask!=15)) assert(bad);
   if($past(run && prev && |(mask&taps))) assert(bad);
  end
  assert(admitted==$past(!rst && ready && !exhausted && epoch!=0));
  if($past(!rst && delay_count==37 && !(&epoch))) assert(epoch==$past(epoch)+1);
  else assert(epoch==$past(epoch));
 end
end
