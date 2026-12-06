IMAGE := yubi-voiceguard:local

.PHONY: run test benchmark dashboard api clean
run:
	docker build -t $(IMAGE) .
	docker run --rm -v "$(CURDIR)/output:/app/output" $(IMAGE)

test:
	PYTHONPATH=src pytest -q

benchmark:
	PYTHONPATH=src python -m voiceguard.benchmark --calls 100000 --workers 1

dashboard:
	streamlit run dashboard.py

api:
	PYTHONPATH=src uvicorn voiceguard.api:app --host 127.0.0.1 --port 8000

clean:
	rm -f output/audit_report.json output/summary.json output/voiceguard.sqlite3
