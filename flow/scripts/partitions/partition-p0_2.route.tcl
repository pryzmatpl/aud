read_db /work/harden/pnr/partition-p0_2.placed.odb
global_route -guide_file /work/harden/pnr/partition-p0_2.route.guide -allow_congestion -congestion_iterations 10
write_db /work/harden/pnr/partition-p0_2.routed.odb
write_def /work/harden/pnr/partition-p0_2.routed.def
puts "PARTITION_ROUTE_DONE p0_2"
exit
