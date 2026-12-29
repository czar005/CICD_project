.PHONY: test demo check down
test:
	python3 -m unittest -v
	bash -n scripts/deploy.sh
	bash -n scripts/demo.sh

demo: test
	bash scripts/demo.sh

check:
	python3 scripts/smoke.py

down:
	docker compose down
