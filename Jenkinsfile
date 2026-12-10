pipeline {
    agent any

    parameters {
        string(
            name: 'REPO_URL',
            defaultValue: 'https://github.com/Lycoris-9/cicd-demo-app',
            description: 'URL of your GitHub Fork'
        )
        string(
            name: 'GIT_BRANCH',
            defaultValue: 'master',
            description: 'Git branch to build'
        )
        booleanParam(
            name: 'RUN_TESTS',
            defaultValue: true,
            description: 'Run unit tests and coverage'
        )
        booleanParam(
            name: 'DEPLOY',
            defaultValue: false,
            description: 'Deploy the application locally'
        )
        string(
            name: 'APP_PORT',
            defaultValue: '18080',
            description: 'Host port for the application'
        )
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    if (!params.REPO_URL?.trim()) {
                        error('REPO_URL must not be empty')
                    }
                    if (!params.GIT_BRANCH?.trim()) {
                        error('GIT_BRANCH must not be empty')
                    }

                    checkout([
                        $class: 'GitSCM',
                        branches: [[name: "*/${params.GIT_BRANCH}"]],
                        userRemoteConfigs: [[url: params.REPO_URL]]
                    ])

                    def shortSha = sh(
                        script: 'git rev-parse --short=7 HEAD',
                        returnStdout: true
                    ).trim()

                    echo "Commit SHA: ${shortSha}"
                    echo "Branch: ${params.GIT_BRANCH}"
                    echo "Build number: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    def requiredFiles = [
                        'src/calculator.py',
                        'src/server.py',
                        'tests/test_server.py',
                        'requirements.txt',
                        'Dockerfile',
                        '.dockerignore',
                        'Jenkinsfile',
                        'ansible/deploy.yml'
                    ]

                    def missingFiles = requiredFiles.findAll {
                        !fileExists(it)
                    }

                    if (missingFiles) {
                        error("Missing required files: ${missingFiles.join(', ')}")
                    }

                    if (!(params.APP_PORT ==~ /[0-9]+/)) {
                        error('APP_PORT must be an integer')
                    }

                    int port = params.APP_PORT.toInteger()
                    if (port < 1024 || port > 65535) {
                        error('APP_PORT must be between 1024 and 65535')
                    }

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('DEPLOY=true requires RUN_TESTS=true')
                    }

                    echo 'Validation passed'
                }
            }
        }

        stage('Install dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                    .venv/bin/pip install flake8 coverage
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '.venv/bin/flake8 src tests'
            }
        }

        stage('Test') {
            when {
                expression { params.RUN_TESTS }
            }
            steps {
                sh '''
                    .venv/bin/coverage run -m unittest discover -s tests -v
                    .venv/bin/coverage xml -o coverage.xml
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    def shortSha = sh(
                        script: 'git rev-parse --short=7 HEAD',
                        returnStdout: true
                    ).trim()

                    def imageName =
                        "student-app:${env.BUILD_NUMBER}-${shortSha}"

                    sh "docker build -t ${imageName} ."

                    writeFile(
                        file: 'build-info.txt',
                        text: """\
SHA: ${shortSha}
Branch: ${params.GIT_BRANCH}
Build number: ${env.BUILD_NUMBER}
Image: ${imageName}
"""
                    )

                    echo "Built image: ${imageName}"
                }
            }
        }

        stage('Deploy') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                script {
                    def shortSha = sh(
                        script: 'git rev-parse --short=7 HEAD',
                        returnStdout: true
                    ).trim()

                    def imageName =
                        "student-app:${env.BUILD_NUMBER}-${shortSha}"

                    sh """
                        ansible-playbook ansible/deploy.yml \
                          -e "image_name=${imageName}" \
                          -e "app_port=${params.APP_PORT}"
                    """
                }
            }
        }

        stage('Verify') {
            when {
                expression { params.DEPLOY }
            }
            steps {
                sh """
                    curl --fail \
                      http://127.0.0.1:${params.APP_PORT}/health
                """
            }
        }
    }

    post {
        always {
            archiveArtifacts(
                artifacts: 'build-info.txt,coverage.xml',
                allowEmptyArchive: true
            )
            echo "Pipeline finished with status: ${currentBuild.currentResult}"
        }
    }
}
