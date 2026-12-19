pipeline {
    agent any
    options { timestamps(); disableConcurrentBuilds() }
    parameters {
        string(name: 'DEPLOY_HOST', defaultValue: '', description: 'Deployment EC2 public/private IP')
        string(name: 'DEPLOY_USER', defaultValue: 'ubuntu', description: 'SSH username on deployment EC2')
    }
    environment {
        IMAGE_NAME = 'jenkins-ec2-demo'
        CONTAINER_NAME = 'jenkins-ec2-demo'
        SSH_CREDENTIALS_ID = 'deploy-ssh-key'
    }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Test') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -r requirements.txt
                    python3 -c "from app import app; c=app.test_client(); assert c.get('/health').status_code == 200"
                '''
            }
        }
        stage('Build Docker Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .'
            }
        }
        stage('Transfer Image') {
            steps {
                script {
                    if (!params.DEPLOY_HOST?.trim()) {
                        error('Set DEPLOY_HOST when starting this pipeline.')
                    }
                }
                sh 'docker save ${IMAGE_NAME}:${BUILD_NUMBER} | gzip > image.tar.gz'
                sshagent(credentials: [SSH_CREDENTIALS_ID]) {
                    sh 'scp -o StrictHostKeyChecking=accept-new image.tar.gz ${DEPLOY_USER}@${DEPLOY_HOST}:/tmp/jenkins-app-image.tar.gz'
                }
            }
        }
        stage('Deploy') {
            steps {
                sshagent(credentials: [SSH_CREDENTIALS_ID]) {
                    sh '''
                        ssh -o StrictHostKeyChecking=accept-new ${DEPLOY_USER}@${DEPLOY_HOST} "set -e;
                          gunzip -c /tmp/jenkins-app-image.tar.gz | sudo docker load;
                          sudo docker stop ${CONTAINER_NAME} 2>/dev/null || true;
                          sudo docker rm ${CONTAINER_NAME} 2>/dev/null || true;
                          sudo docker run -d --restart unless-stopped --name ${CONTAINER_NAME} -p 80:5000 ${IMAGE_NAME}:${BUILD_NUMBER};
                          rm -f /tmp/jenkins-app-image.tar.gz"
                    '''
                }
            }
        }
    }
    post {
        success { echo "Deployment complete. Open http://${params.DEPLOY_HOST}/" }
        always { sh 'rm -f image.tar.gz || true' }
    }
}
