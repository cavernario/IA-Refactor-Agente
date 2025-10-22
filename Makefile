.PHONY: setup local build push deploy

setup:
	cd packages/agent && npm ci
	cd packages/services/parser-py && pip install -e .

local:
	docker compose -f infra/local/docker-compose.yml up --build

build:
	docker build -t $(GCP_REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(AR_REPO)/agent:dev packages/agent
	docker build -t $(GCP_REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(AR_REPO)/parser:dev packages/services/parser-py

push:
	gcloud auth configure-docker $(GCP_REGION)-docker.pkg.dev -q
	docker push $(GCP_REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(AR_REPO)/agent:dev
	docker push $(GCP_REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(AR_REPO)/parser:dev

deploy:
	gcloud run deploy parser-py --image $(GCP_REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(AR_REPO)/parser:dev --region $(GCP_REGION) --allow-unauthenticated
	PARSER_URL=$(gcloud run services describe parser-py --region $(GCP_REGION) --format='value(status.url)'); \
	gcloud run deploy agent-refactor --image $(GCP_REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(AR_REPO)/agent:dev --region $(GCP_REGION) --allow-unauthenticated --set-env-vars PARSER_URL=$$PARSER_URL
