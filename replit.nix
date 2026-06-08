{ pkgs }: {
  deps = [
    pkgs.vim
    pkgs.python314
    pkgs.uv
    pkgs.file
    pkgs.gcc
    pkgs.zlib         
    pkgs.zlib.dev
  ];
  env = {
    LD_LIBRARY_PATH = "${pkgs.gcc.cc.lib}/lib";
  };
}