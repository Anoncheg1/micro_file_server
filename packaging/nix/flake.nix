{
  description = "Micro file server NixOS image";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
    in {
      packages.${system}.micro-file-server = pkgs.callPackage ./default.nix { };

      nixosConfigurations.my-template = nixpkgs.lib.nixosSystem {
        inherit system;
        modules = [
          ({ ... }: {
            boot.isContainer = true;
            networking.hostName = "micro-file-server";
            networking.firewall.allowedTCPPorts = [ 8080 ];
            environment.systemPackages = [ self.packages.${system}.micro-file-server ];
            system.stateVersion = "24.11";
          })
        ];
      };
    };
}
