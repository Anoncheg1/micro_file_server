# Copyright 2026 Anoncheg1
# Distributed under the terms of the GNU General Public License v3

EAPI=8

PYTHON_COMPAT=( python3_{11..14} )
inherit python-single-r1

DESCRIPTION="Micro file server"
HOMEPAGE="https://github.com/Anoncheg1/micro_file_server"
MFS_VERSION="0.3"
SRC_URI="https://github.com/Anoncheg1/micro_file_server/archive/refs/tags/v${MFS_VERSION}.tar.gz -> ${PN}-${MFS_VERSION}.tar.gz"

LICENSE="AGPL-3.0-or-later"
SLOT="0"
KEYWORDS="~amd64"
IUSE="+cryptography -gunicorn"

RDEPEND="
	${PYTHON_DEPS}
	$(python_gen_cond_dep '
		dev-python/flask[${PYTHON_USEDEP}]
		dev-python/jinja2[${PYTHON_USEDEP}]
		dev-python/werkzeug[${PYTHON_USEDEP}]
	')
	cryptography? ( dev-python/cryptography )
	gunicorn? ( dev-python/gunicorn )
"
DEPEND="${RDEPEND}"

REQUIRED_USE="${PYTHON_REQUIRED_USE}"

src_install() {
	# Package the application into site-packages.
	mkdir -p "${T}/micro_file_server"
	cp micro_file_server/__main__.py "${T}/micro_file_server/"
	touch "${T}/micro_file_server/__init__.py"
	cd "${T}" || die
	python_domodule micro_file_server

	# Install certificates under /usr/share.
	cd "${S}" || die
	insinto /usr/share/${PN}
	doins -r .cert

	# Console wrapper.
	cat > "${T}/micro-file-server" <<'EOF'
#!/usr/bin/env python3
import shutil
import sys

if shutil.which("gunicorn"):
    from gunicorn.app.wsgiapp import WSGIApplication

    app = WSGIApplication(
        "micro_file_server.__main__:app",
        sys.argv[1:],
    )
    sys.exit(app.run())
else:
    from micro_file_server.__main__ import main
    sys.exit(main())
EOF
	python_doscript "${T}/micro-file-server"
	doman "${S}/micro-file-server.1"
}
