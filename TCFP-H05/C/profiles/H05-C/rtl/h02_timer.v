module h02_timer(input wire clk,rst,run,issue,busy,fire,input wire [3:0] taps,
 input wire done,input wire [4:0] index,output wire [31:0] word,output wire usable,output wire [31:0] status,output wire [31:0] generation,input wire boot);
 reg [63:0] tick,first,last;
 reg [31:0] epoch=1,seq,total,n;
 reg armed=0, exhausted=0,prev,active,fired,bad;
 reg [3:0] mask;
 reg [23:0] base;
 reg [7:0] start,s,f,l;
 wire [7:0] age=tick[7:0]-start;
 reg [31:0] detail[0:5];
 reg [31:0] snap[0:17];
 reg [13:0] delay_count,origin;
 reg [13:0] cal[0:5];
 wire ready=delay_count==10039;
 assign word=index<18 ? snap[index] : {18'b0,cal[index-18]};
 assign usable=ready && !exhausted && epoch!=0 && !rst;
 assign generation=epoch;
 assign status={8'hd2,2'b0,armed,exhausted,ready,usable,|epoch,rst,2'b0,delay_count};
 wire invalid=!usable||bad||active||!n||issue||done||fire||(|taps)||busy||tick[23:0]==base||!ready;
 integer k;
 always @(posedge clk) begin
  if(rst) armed<=0;
  else if(usable) armed<=1;
  if(rst) begin
   if(boot) begin
    epoch<=1;
    exhausted<=0;
   end else if(armed) begin
    if(&epoch) exhausted<=1;
    else epoch<=epoch+1'b1;
   end
   tick<=0; delay_count<=0; origin<=0;
   prev<=0; active<=0; fired<=0; mask<=0; bad<=0;
   seq<=0; total<=0; n<=0; first<=0; last<=0;
   base<=0; start<=0; s<=0; f<=0; l<=0;
   for(k=0;k<18;k=k+1) snap[k]<=0;
   snap[0]<=32'h48303402;
   for(k=0;k<6;k=k+1) begin detail[k]<=0;cal[k]<=0;end
  end else begin
   tick<=tick+1'b1; prev<=run;
   if(!ready) delay_count<=delay_count+1'b1;
   case(delay_count)
    37: origin<=tick[13:0];
    38: cal[0]<=tick[13:0]-origin;
    39: cal[1]<=tick[13:0]-origin;
    47: cal[2]<=tick[13:0]-origin;
    137: cal[3]<=tick[13:0]-origin;
    1037: cal[4]<=tick[13:0]-origin;
    10037: cal[5]<=tick[13:0]-origin;
   endcase
   if(!prev && run) begin
    if(!(&seq)) seq<=seq+1'b1; base<=tick[23:0]; n<=0; total<=0;
    bad<=issue||done||fire||(|taps)||busy||(&seq)||epoch==0;
    active<=0;
    for(k=0;k<6;k=k+1) detail[k]<=0;
   end else if(run) begin
    if(tick[23:0]==base) bad<=1;
    if(active && age==0) bad<=1;
    if(issue) begin
     if(busy||active||fire||done||(|taps)) bad<=1;
     if(!n) first<=tick;
     active<=1; fired<=0; mask<=0; start<=tick[7:0];
    end
    if(fire) begin
     if(!active||fired||done||(|taps)) bad<=1;
     fired<=1; s<=age;
    end
    if(|taps) begin
     if(!active||!fired||done||(|(mask&taps))) bad<=1;
     if(!mask) f<=age;
     l<=age; mask<=mask|taps;
    end
    if(done) begin
     if(!active||!fired||mask!=15) bad<=1;
     active<=0; last<=tick; total<=total+age;
     if(n<6) detail[n[2:0]]<={s,f,l,age};
     n<=n+1'b1;
    end
   end else if(prev) begin
    snap[1]<=epoch; snap[2]<=seq;
    snap[3]<={28'b0,ready,n>6,invalid,!invalid};
    snap[4]<=first[63:32];snap[5]<=first[31:0];
    snap[6]<=last[63:32];snap[7]<=last[31:0];
    snap[8]<=n;snap[9]<=total;
    snap[10]<={8'b0,first[23:0]-base};
    snap[11]<=tick[31:0]-last[31:0];
    for(k=0;k<6;k=k+1) snap[12+k]<=detail[k];
   end else begin
    snap[1]<=epoch;
    snap[3][3]<=usable;
   end
  end
 end
endmodule
