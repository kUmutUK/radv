{
  description = "Temporary patched RADV build environment";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { self, nixpkgs }: let
    system = "x86_64-linux";
    pkgs = import nixpkgs { inherit system; };
  in {
    devShells.${system}.default = pkgs.mkShell {
      packages = with pkgs; [
        curl git meson ninja pkg-config glslang flex bison
        (python3.withPackages (ps: with ps; [ mako pyyaml packaging ]))
      ];
      buildInputs = with pkgs; [
        libdrm zlib zstd libelf expat systemd
        wayland wayland-protocols wayland-scanner
        spirv-tools vulkan-headers
        libxcb libxcb-keysyms libx11 libxrandr libxfixes libxext
        libxxf86vm xorgproto libxshmfence
      ];
    };
  };
}
