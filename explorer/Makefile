# The public explorer of the review, the "SOSA/SSN Usage Observatory" (README.md), and its
# deployment on ci.mines-stetienne.fr: a container (deploy/compose.yaml, 127.0.0.1:8115) behind
# Apache, under /sosa-ssn-observatory/ (deploy/sosa-ssn-observatory.conf, in sites-available).
# `make deploy` opens one SSH connection, after three beeps: touch the YubiKey.

CI    ?= ci
DIR   ?= /var/www/sosa-ssn-observatory
STAGE ?= /tmp/sosa-ssn-observatory-deploy
BEEP   = for i in 1 2 3; do paplay /usr/share/sounds/freedesktop/stereo/bell.oga 2>/dev/null || printf '\a'; done
FILES  = index.html app.js style.css examples.js kg-worker.js README.md
EXTRA  = $(wildcard sw.js sparklis vendor competency)
# rdflib and pyLODE, for the competency questions and the linked data (the graph is ours)
PY    ?= $(HOME)/.venvs/sosa-article/bin/python
# Playwright and its Chromium, for the time to load the graph in a browser (`make load-time`)
PW    ?= $(HOME)/.venvs/grr/bin/python
PORT  ?= 8796

.PHONY: public load-time figure deploy clean

# the public version: no quotation of the works (Maxime, 2026-11-14); then the competency
# questions answered on its graph (results/competency-questions.json), and its linked data:
# data/kg.nt (the index of deploy/serve.py), the vocabulary vocab.ttl/.rdf/.jsonld/.nt and its
# pyLODE page vocab.html
public:
	rm -rf build/public build/deploy
	mkdir -p build/public/data build/deploy
	cd .. && python3 -I scripts/build_kg.py --public explorer/build/public/data
	cd .. && $(PY) -I scripts/competency_questions.py --graph explorer/build/public/data/kg.ttl.gz
	cd .. && $(PY) -I scripts/linked_data.py explorer/build/public
	cp $(FILES) build/public/
	$(if $(EXTRA),cp -r $(EXTRA) build/public/,)
	cp deploy/Dockerfile deploy/compose.yaml deploy/serve.py deploy/sosa-ssn-observatory.conf build/deploy/

# the time to load the public graph in headless Chromium, served by deploy/serve.py on
# 127.0.0.1:$(PORT) (results/kg-browser-load.json); then the competency questions again, so
# that their JSON carries it
load-time:
	cd .. && $(PW) -I scripts/browser_load_time.py --root explorer/build/public --port $(PORT)
	cd .. && $(PY) -I scripts/competency_questions.py --graph explorer/build/public/data/kg.ttl.gz

# the figure of the data model in vocab.html, from kg-model.drawio (the draw.io desktop CLI):
# a PDF, then an SVG whose text is outlines (draw.io's own SVG puts its labels in images)
figure:
	mkdir -p build/fig
	drawio -x -f pdf --crop -o build/fig/kg-model.pdf kg-model.drawio
	pdftocairo -svg build/fig/kg-model.pdf kg-model.svg

# one connection: the site and the container, the Apache site, a configuration test, a reload
deploy: public
	$(BEEP); tar -C build -czf - public deploy | ssh $(CI) \
	  'set -e; sudo install -d -o $$(id -un) -g $$(id -gn) $(DIR) $(DIR)/site $(DIR)/deploy; \
	   mkdir -p $(STAGE); tar -C $(STAGE) -xzf -; \
	   rsync -a --delete $(STAGE)/public/ $(DIR)/site/; rsync -a --delete $(STAGE)/deploy/ $(DIR)/deploy/; \
	   cd $(DIR)/deploy && sudo docker compose up -d --build --force-recreate 2>&1 | tail -2; sleep 3; curl -sf http://127.0.0.1:8115/healthz | grep -qx ok || { echo "the observatory container does not answer on 8115: Apache left as it was"; exit 1; }; \
	   sudo cp $(DIR)/deploy/sosa-ssn-observatory.conf /etc/apache2/sites-available/sosa-ssn-observatory.conf; \
	   sudo a2ensite -q sosa-ssn-observatory; sudo rm -f /etc/apache2/conf-enabled/sosa-ssn-observatory.conf; \
	   sudo apache2ctl configtest && sudo systemctl reload apache2; \
	   curl -s -o /dev/null -w "%{http_code}\n" https://ci.mines-stetienne.fr/sosa-ssn-observatory/'

clean:
	rm -rf build
