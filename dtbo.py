from pathlib import Path
import struct,subprocess,re,sys,hashlib
b=Path(sys.argv[1]).read_bytes()
print('SHA256',hashlib.sha256(b).hexdigest())
magic,size,hdr,step,n,off,page,v=struct.unpack_from('>8I',b)
assert magic==0xd7b7ab1e and size<=len(b) and step>=32 and off+step*n<=size
print('bytes',len(b),'table',size,'entries',n,'page',page,'version',v)
for i in range(n):
 length,start,board,rev,*custom=struct.unpack_from('>8I',b,off+i*step)
 assert start+length<=size
 data=b[start:start+length]
 d=subprocess.run(['dtc','-q','-q','-I','dtb','-O','dts'],input=data,capture_output=True,check=True).stdout.decode()
 Path('cache/dt%d.dts'%i).write_text(d)
 print(i,hex(board),rev,start,length, re.findall('model = "(.*?)"',d)[:1])
 print('  ',sorted(set(x for x in re.findall('compatible = "(.*?)"',d) if re.search('goodix|focal|touch|ums|ilitek|wifi|chipone|novatek|himax|gt9|chipse|silead|gsl',x,re.I))))
 if 'GSL3670' in d:
  for key in ['gsl_name','TP_MAX_X','TP_MAX_Y','x_reverse','y_reverse','xy_swap']:
   print(key, re.findall(r'\b'+key+r'\s*=\s*([^;]+);',d))
  print('panel candidate',re.findall(r'\b(lcd_\w+)\s*\{',d)[:4])
  print('timings',[(int(x,0),int(y,0)) for x,y in re.findall(r'hactive = <(\w+)>;\s*vactive = <(\w+)>;',d)])
if b[-64:-60]==b'AVBf':
 print('AVB footer major,minor,original_size,vbmeta_offset,vbmeta_size',struct.unpack_from('>IIQQQ',b,len(b)-60))
