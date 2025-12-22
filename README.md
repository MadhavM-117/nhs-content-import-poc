# NHS Wagtail POC

A proof-of-concept Wagtail site demonstrating Word document import with NHS UK frontend styling.

## Features

- **Word Document Import**: Import `.docx` files directly into Wagtail pages using [wagtail-content-import](https://github.com/torchbox/wagtail-content-import)
- **NHS Frontend Blocks**: Full set of NHS UK Design System components via [wagtail-nhsuk-frontend](https://github.com/nhsuk/wagtail-nhsuk-frontend)
- **Docker Development**: PostgreSQL database and Python web server in containers

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- [Poetry](https://python-poetry.org/docs/#installation) (Python package manager)
- Python 3.11+

## Quick Start

```bash
# Clone and enter project
cd nhs

# Install local dependencies (creates .venv/)
poetry config virtualenvs.in-project true
poetry install

# Start Docker containers
poetry run fab start

# Run database migrations
poetry run fab migrate

# Enter the web container
poetry run fab sh

# Inside container: create admin user and start server
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Then visit:
- **Admin**: http://localhost:8000/admin/
- **Site**: http://localhost:8000/

## Fabric Commands

| Command | Description |
|---------|-------------|
| `fab start` | Start Docker containers |
| `fab stop` | Stop containers |
| `fab destroy` | Remove containers and volumes |
| `fab sh` | Open shell in web container |
| `fab migrate` | Run database migrations |
| `fab test` | Run tests |

Run with `poetry run fab <command>` or activate the venv first: `source .venv/bin/activate`

## POC Demo: Importing a Word Document

1. Log into the admin at http://localhost:8000/admin/
2. Go to **Pages** and create a **Home Page** first
3. Under the Home Page, add a new **Content Page**
4. Click the **"Import"** button in the page editor
5. Upload a `.docx` Word file
6. Content (headings, paragraphs, images) is mapped to StreamField blocks
7. Publish the page and view it with NHS frontend styling

## Project Structure

```
nhs/
├── docker-compose.yml       # Docker services
├── Dockerfile               # Python container
├── pyproject.toml           # Dependencies
├── fabfile.py               # Development tasks
├── manage.py
└── nhs/
    ├── settings/
    │   ├── base.py          # Core settings
    │   ├── dev.py           # Development overrides
    │   └── test.py          # Test settings
    ├── urls.py
    ├── templates/
    │   └── base.html        # NHS header/footer
    └── home/
        ├── blocks.py        # NHS StreamField blocks
        ├── mappers.py       # Word → StreamField mapper
        ├── models.py        # HomePage, ContentPage
        └── templates/
            └── home/
                ├── home_page.html
                └── content_page.html
```

## Key Components

### Content Import Mapper (`nhs/home/mappers.py`)

Maps Word document elements to StreamField blocks:
- HTML/paragraphs → `richtext` block
- Headings → `heading` block
- Images → `image` block

### NHS Blocks (`nhs/home/blocks.py`)

Available blocks include:
- Action links, Warning callouts, Inset text
- Cards, Expanders, Details
- Do/Don't lists, Panels, Promos
- Summary lists

## Running Tests

```bash
poetry run fab test
```

Tests run with `nhs.settings.test` configuration.
