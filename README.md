# GitHub → Jenkins → Docker → AWS EC2 CI/CD

A learning project: Jenkins checks out this GitHub repository, tests the Flask app, builds a Docker image, transfers it to a second EC2 instance over SSH, and runs it on port 80.

## Architecture
1. EC2 #1: Jenkins server and build tools.
2. EC2 #2: Ubuntu deployment server with Docker.
3. Open `http://DEPLOYMENT_EC2_PUBLIC_IP/` after a successful pipeline.

## 1. Launch two Ubuntu EC2 instances

For a lab, use a small Jenkins instance (Jenkins needs memory) and a small deployment instance. Check current AWS pricing and Free Tier eligibility.

Security groups:
- Jenkins EC2: TCP 8080 from **your IP only**; TCP 22 from **your IP only**.
- Deployment EC2: TCP 80 from `0.0.0.0/0` (and `::/0` if using IPv6); TCP 22 from the **Jenkins EC2 security group** only.
- Do not expose Docker's remote API port 2375.

## 2. Install Docker on BOTH Ubuntu instances

Run on each EC2:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
```

## 3. Install Jenkins on EC2 #1

Follow the official, current Ubuntu instructions: https://www.jenkins.io/doc/book/installing/linux/

Install the Java version required by your Jenkins release. In Jenkins setup, install suggested plugins, plus **Pipeline**, **Git**, and **SSH Agent**.

Install tools:

```bash
sudo apt-get update
sudo apt-get install -y git python3 python3-venv openssh-client
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

Verify Docker access for Jenkins:

```bash
sudo -u jenkins docker version
sudo -u jenkins git --version
sudo -u jenkins python3 --version
```

The Docker group grants root-equivalent privileges. Only trusted Jenkins users and jobs should have this access.

## 4. Configure SSH deployment credentials

Create a dedicated SSH key pair for Jenkins. Add its public key to the deployment user's `~/.ssh/authorized_keys`. On the deployment host:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

In Jenkins, go to **Manage Jenkins → Credentials → Add Credentials**:
- Kind: **SSH Username with private key**
- ID: `deploy-ssh-key`
- Username: `ubuntu` (usual Ubuntu AMI user)
- Private key: the matching private key

The deployment user must be able to run Docker using `sudo`. Do not enable broad, unrestricted passwordless sudo on a production host. Test SSH connectivity from the Jenkins service account.

## 5. Push this project to GitHub

Create an empty GitHub repository, then run in this project folder:

```bash
git init
git add .
git commit -m "Add Jenkins Docker EC2 CI/CD pipeline"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

## 6. Create Jenkins pipeline job

1. Jenkins → **New Item** → enter `aws-ec2-docker-cicd` → choose **Pipeline**.
2. Pipeline Definition: **Pipeline script from SCM**.
3. SCM: **Git**; enter your GitHub repository URL.
4. Branch: `*/main`; Script Path: `Jenkinsfile`.
5. Save → **Build with Parameters**.
6. Set `DEPLOY_HOST` to deployment EC2's public IPv4 address; keep `DEPLOY_USER` as `ubuntu`.
7. Run the build and inspect Console Output.

For automatic builds after GitHub pushes, configure a GitHub webhook to `http://JENKINS_PUBLIC_IP:8080/github-webhook/`, enable the GitHub hook trigger in the job, and secure the Jenkins endpoint. For real deployments, prefer HTTPS and restricted ingress.

## 7. Verify

Open `http://DEPLOYMENT_EC2_PUBLIC_IP/` and `http://DEPLOYMENT_EC2_PUBLIC_IP/health`.

On deployment EC2:

```bash
sudo docker ps
sudo docker logs jenkins-ec2-demo
```

## Troubleshooting
- Website timeout: verify deployment security group TCP 80, public IPv4, internet route, and UFW.
- SSH timeout: verify deployment security group TCP 22 source is Jenkins security group.
- Permission denied: check SSH key, `ubuntu` username, and `authorized_keys`.
- Docker permission denied on Jenkins: confirm Jenkins is in the Docker group and restart Jenkins.
- Port 80 busy: stop the process/container already using it.

## Security and cost
Never commit SSH private keys, AWS access keys, or passwords to GitHub. Keep Jenkins UI and SSH restricted to trusted sources. EC2, EBS, public IPv4, and data transfer can incur charges; stop or terminate lab resources when done. Use HTTPS/TLS for real applications; plain HTTP is for this temporary learning demo only.
