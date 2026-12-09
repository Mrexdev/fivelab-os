bootc --source-imgref containers-storage:localhost/fivelab-os:latest --target-imgref ghcr.io/mrexdev/fivelab-os:latest
bootloader --append "rootflags=compress=zstd:1"
