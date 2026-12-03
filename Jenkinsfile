pipeline {
    agent any
    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }
    triggers { pollSCM('H/5 * * * *') }
    environment {
        IMAGE = 'ghcr.io/hassaine2026-byte/fee-calculator'
    }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Install dependencies') {
            steps {
                sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt'
            }
        }
        stage('API smoke check') {
            steps {
                sh '''
                    set -eu
                    .venv/bin/uvicorn app:app --host 127.0.0.1 --port 18000 > app.log 2>&1 &
                    server=$!
                    trap 'kill "$server" 2>/dev/null || true' EXIT
                    for attempt in $(seq 1 20); do
                        kill -0 "$server"
                        if curl -fsS http://127.0.0.1:18000/health > health.json; then break; fi
                        sleep 1
                    done
                    python3 -c 'import json; assert json.load(open("health.json"))["status"] == "ok"'
                    curl -fsS -H 'Content-Type: application/json' -d '{"amount":"99.99","rate_percent":"2"}' http://127.0.0.1:18000/fees > fee.json
                    python3 -c 'import json; assert json.load(open("fee.json"))["fee"] == "2.00"'
                '''
            }
        }
        stage('Build Docker image') {
            steps {
                sh 'docker build --label org.opencontainers.image.source=https://github.com/hassaine2026-byte/Fee-Calculator -t "$IMAGE:$BUILD_NUMBER" .'
            }
        }
        stage('Publish to GHCR') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'ghcr-publisher', usernameVariable: 'GHCR_USER', passwordVariable: 'GHCR_TOKEN')]) {
                    sh '''
                        set +x
                        set -eu
                        umask 077
                        DOCKER_CONFIG=$(mktemp -d)
                        export DOCKER_CONFIG
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT
                        printf '%s' "$GHCR_TOKEN" | docker login ghcr.io -u "$GHCR_USER" --password-stdin
                        docker push "$IMAGE:$BUILD_NUMBER"
                    '''
                }
            }
        }
        stage('Trigger UAT deployment') {
            steps {
                build job: '/Deploy to UAT',
                    parameters: [string(name: 'IMAGE_BUILD', value: env.BUILD_NUMBER)],
                    wait: false
            }
        }
    }
}
