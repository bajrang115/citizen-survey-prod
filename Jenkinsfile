pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timestamps()
    }

    environment {
        AWS_REGION   = 'ap-southeast-2'
        AWS_ACCOUNT  = '708753679686'
        ECR_REGISTRY = "${AWS_ACCOUNT}.dkr.ecr.${AWS_REGION}.amazonaws.com"
        IMAGE_TAG    = "${env.GIT_COMMIT.take(8)}"
    }

    stages {
        stage('Validate & Lint') {
            steps {
                dir('infra/terraform') {
                    sh '''
                        terraform fmt -check -recursive
                        terraform init -backend=false
                        terraform validate
                    '''
                }
            }
        }

        stage('Build Docker Images') {
            steps {
                sh '''
                    docker build -t ${ECR_REGISTRY}/survey-backend:${IMAGE_TAG} ./app/backend
                    docker build -t ${ECR_REGISTRY}/survey-frontend:${IMAGE_TAG} ./app/frontend
                '''
            }
        }

        stage('Push Images to ECR') {
            when {
                anyOf {
                    branch 'stage'
                    branch 'dev'
                    branch 'main'
                }
            }
            steps {
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'awsvalidcred']]) {
                    sh '''
                        aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_REGISTRY}
                        docker push ${ECR_REGISTRY}/survey-backend:${IMAGE_TAG}
                        docker push ${ECR_REGISTRY}/survey-frontend:${IMAGE_TAG}
                    '''
                }
            }
        }

        stage('Terraform Plan') {
            when {
                anyOf {
                    branch 'stage'
                    branch 'dev'
                    branch 'main'
                }
            }
            steps {
                script {
                    env.TARGET_ENV = (env.BRANCH_NAME == 'main') ? 'prod' : env.BRANCH_NAME
                }
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'awsvalidcred']]) {
                    dir('infra/terraform') {
                        sh '''
                            terraform init
                            terraform workspace select ${TARGET_ENV} || terraform workspace new ${TARGET_ENV}
                            terraform plan -var-file="envs/${TARGET_ENV}.tfvars" -out=tfplan
                        '''
                    }
                }
            }
        }

        stage('Prod Approval Gate') {
            when {
                branch 'main'
            }
            steps {
                input message: 'Approve Production Infrastructure & EKS Deployment?', ok: 'Deploy to Prod'
            }
        }

        stage('Stage Approval Gate') {
            when {
                branch 'stage'
            }
            steps {
                input message: 'Approve the lower-cost Stage infrastructure and deployment?', ok: 'Deploy to Stage'
            }
        }

        stage('Terraform Apply (AWS EKS & RDS)') {
            when {
                anyOf {
                    branch 'stage'
                    branch 'dev'
                    branch 'main'
                }
            }
            steps {
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'awsvalidcred']]) {
                    dir('infra/terraform') {
                        sh 'terraform apply -auto-approve tfplan'
                    }
                }
            }
        }

        stage('Deploy to EKS Cluster') {
            when {
                anyOf {
                    branch 'stage'
                    branch 'dev'
                    branch 'main'
                }
            }
            steps {
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'awsvalidcred']]) {
                    sh '''
                        set -o pipefail
                        CLUSTER_NAME="citizen-survey-${TARGET_ENV}"
                        NAMESPACE="survey-${TARGET_ENV}"

                        aws eks update-kubeconfig --name ${CLUSTER_NAME} --region ${AWS_REGION}
                        kubectl create namespace ${NAMESPACE} --dry-run=client -o yaml | kubectl apply -f -

                        SECRET_ARN=$(cd infra/terraform && terraform output -raw database_secret_arn)
                        set +x
                        aws secretsmanager get-secret-value \\
                          --secret-id ${SECRET_ARN} \\
                          --region ${AWS_REGION} \\
                          --query SecretString \\
                          --output text | python3 -c 'import json,sys; d=json.load(sys.stdin); print("DB_HOST="+d["host"]); print("DB_PORT="+str(d["port"])); print("DB_NAME=surveydb"); print("DB_USER="+d["username"]); print("DB_PASSWORD="+d["password"])' | \\
                          kubectl create secret generic survey-db-secret \\
                            --namespace ${NAMESPACE} \\
                            --from-env-file=/dev/stdin \\
                            --dry-run=client -o yaml | kubectl apply -f -

                        kubectl delete job survey-db-migrate --namespace ${NAMESPACE} --ignore-not-found=true

                        cd k8s/overlays/${TARGET_ENV}
                        kustomize edit set image \
                          "survey-backend:placeholder=${ECR_REGISTRY}/survey-backend:${IMAGE_TAG}" \
                          "survey-frontend:placeholder=${ECR_REGISTRY}/survey-frontend:${IMAGE_TAG}"

                        kubectl apply -k .
                        kubectl wait --for=condition=complete job/survey-db-migrate -n ${NAMESPACE} --timeout=300s
                        kubectl rollout status deployment/survey-backend -n ${NAMESPACE} --timeout=300s
                        kubectl rollout status deployment/survey-frontend -n ${NAMESPACE} --timeout=300s

                        APP_URL=$(cd ../../../infra/terraform && terraform output -raw load_balancer_dns_name)
                        echo "Survey application URL: http://${APP_URL}"
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f || true'
        }
    }
}
