import subprocess
from shlex import quote

from invoke import task
from invoke.tasks import task

PROJECT_NAME = "nhs"
LOCAL_DATABASE_NAME = "nhs"
LOCAL_DATABASE_USERNAME = "nhs"


def dexec(cmd, service="web"):
    """Execute command in docker container"""
    return subprocess.run(
        ["docker-compose", "exec", "-T", service, "bash", "-c", cmd]
    )


@task
def start(c):
    """Start the development environment"""
    subprocess.run(["docker-compose", "up", "-d"])


@task
def stop(c):
    """Stop the development environment"""
    subprocess.run(["docker-compose", "stop"])


@task
def destroy(c):
    """Destroy development environment containers (database will be lost!)"""
    subprocess.run(["docker-compose", "down", "-v"])


@task
def sh(c, service="web"):
    """Run bash in a local container"""
    subprocess.run(["docker-compose", "exec", service, "bash"])


@task
def test(c):
    """Run python tests in the web container"""
    subprocess.run([
        "docker-compose", "exec", "web",
        "python", "manage.py", "test",
        "--settings=nhs.settings.test"
    ])


@task
def migrate(c):
    """Run database migrations"""
    subprocess.run([
        "docker-compose", "exec", "web",
        "python", "manage.py", "migrate"
    ])


@task
def makemigrations(c):
    """Create new migrations"""
    subprocess.run([
        "docker-compose", "exec", "web",
        "python", "manage.py", "makemigrations"
    ])


@task
def createsuperuser(c):
    """Create a superuser"""
    subprocess.run([
        "docker-compose", "exec", "web",
        "python", "manage.py", "createsuperuser"
    ])


@task
def runserver(c):
    """Run the development server"""
    subprocess.run([
        "docker-compose", "exec", "web",
        "python", "manage.py", "runserver", "0.0.0.0:8000"
    ])
