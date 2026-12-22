from pathlib import Path
import difflib
r=Path('profiles/H03-R').resolve()
c=r.parent/'H03-C'
p=r/'rtl/tcfp_cmd_interface.v'
q=c/p.name
s=p.read_text()
a=s.index('                    PR_WAIT: begin')
b=s.index('                    default:',a)
mid=s[a:b]
assert mid.count('PR_LAUNCH')==2
mid=mid.replace('prog_state       <= PR_LAUNCH;',"""prog_mem_raddr   <= prog_start_idx;
                                    prog_state       <= PR_FETCH;""").replace('prog_state <= PR_LAUNCH;',"""prog_mem_raddr <= prog_idx + 16'd1;
                                prog_state <= PR_FETCH;""")
assert mid.count('PR_FETCH')==2
q.write_text(s[:a]+mid+s[b:])
(c/'changes.diff').write_text(''.join(difflib.unified_diff(s.splitlines(True),q.read_text().splitlines(True),str(p),str(q))))
(c/'sources').write_text((r/'sources').read_text().replace(str(p),str(q)))
