pipeline {
  agent any

  environment {
    IMAGE_NAME = 'library-reservation'
  }

  stages {
    stage('Checkout') {
      steps { checkout scm }
    }
    stage('Install') {
      steps {
        sh 'python3 -m venv venv'
        sh '. venv/bin/activate && pip install -r requirements.txt'
      }
    }
    stage('Test') {
      steps {
        sh '. venv/bin/activate && pytest'
      }
    }
    stage('Docker Build') {
      steps {
        sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .'
      }
    }
  }

  post {
    success { echo 'Pipeline passed' }
    failure { echo 'Pipeline failed' }
  }
}
