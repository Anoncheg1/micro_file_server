{ lib, python3Packages }:

python3Packages.buildPythonApplication {
  pname = "micro-file-server";
  version = "0.2";
  src = lib.cleanSource ../..;

  format = "pyproject";
  nativeBuildInputs = [ python3Packages.hatchling ];
  propagatedBuildInputs = [ python3Packages.flask ];

  meta = with lib; {
    description = "Simple HTTP file server with upload support";
    homepage = "https://github.com/Anoncheg1/micro_file_server";
    license = licenses.agpl3Only;
    platforms = platforms.linux;
    mainProgram = "mfs";
  };
}
