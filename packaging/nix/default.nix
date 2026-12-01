{ lib, python3, python3Packages }:

python3Packages.buildPythonApplication {
  pname = "micro-file-server";
  version = "1.0.1";
  src = lib.cleanSource ../..;

  format = "other";
  dontBuild = true;
  propagatedBuildInputs = [ python3Packages.flask python3Packages.jinja2 python3Packages.werkzeug ];

  installPhase = ''
    mkdir -p $out/lib/python${python3.pythonVersion}/site-packages/micro_file_server
    cp micro_file_server/__main__.py $out/lib/python${python3.pythonVersion}/site-packages/micro_file_server/
    cp micro_file_server/__init__.py $out/lib/python${python3.pythonVersion}/site-packages/micro_file_server/

    mkdir -p $out/bin
    cat > $out/bin/micro-file-server <<'EOF'
    #!/usr/bin/env python3
    from micro_file_server.__main__ import main
    raise SystemExit(main())
    EOF
    chmod 0755 $out/bin/micro-file-server
    ln -s micro-file-server $out/bin/mfs
  '';

  meta = with lib; {
    description = "Simple HTTP file server with upload support";
    homepage = "https://github.com/Anoncheg1/micro_file_server";
    license = licenses.agpl3Only;
    platforms = platforms.linux;
    mainProgram = "micro-file-server";
  };
}
