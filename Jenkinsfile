pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Verify Artifacts') {
            steps {
                bat 'if not exist models\\fraud_model.joblib exit /b 1'
                bat 'if not exist k8s\\deployment.yaml exit /b 1'
                bat 'if not exist k8s\\service.yaml exit /b 1'
                bat 'if not exist terraform\\main.tf exit /b 1'
                bat 'if not exist monitoring\\prometheus.yml exit /b 1'
            }
        }
        stage('Test API Import') {
            steps {
                bat '.venv\\Scripts\\python.exe -c "import src.app; print(src.app.app.title)"'
            }
        }
        stage('Docker Build') {
            steps {
                bat 'docker info >nul 2>&1 && docker build -t fraud-detection-api:1.0 . || echo Skipping docker build (daemon not running)'
            }
        }
        stage('K8s Deploy') {
            steps {
                bat 'kubectl cluster-info >nul 2>&1 && kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml || echo Skipping kubectl apply (cluster not running)'
            }
        }
    }
}
