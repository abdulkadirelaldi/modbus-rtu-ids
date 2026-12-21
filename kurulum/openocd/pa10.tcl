init
for {set i 0} {$i < 6} {incr i} {
  set v [read_memory 0x40020010 32 1]
  echo "IDR $v  PA10=[expr {($v >> 10) & 1}]"
  sleep 200
}
shutdown
