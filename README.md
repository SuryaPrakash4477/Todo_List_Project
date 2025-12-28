# Django To-Do List Application

A full-featured To-Do list application built with Django and Django REST Framework. This application provides both a web interface and RESTful APIs for managing tasks.

## Features

- **CRUD Operations**: Create, Read, Update, and Delete tasks
- **Search & Filter**: Search tasks by title/description and filter by status
- **Due Date Tracking**: Set due dates and track overdue tasks
- **Modern UI**: Responsive web interface with card-based layout
- **RESTful API**: Complete API with proper HTTP methods and pagination
- **Status Management**: Track tasks as Pending, In Progress, Completed, or Cancelled
- **Logging**: Comprehensive logging for debugging and monitoring
- **Error Handling**: Robust exception handling throughout the application
- **Extensive Testing**: 37 unit tests for models, views, and APIs
- **API Documentation**: Built-in browsable API documentation

## Technology Stack

- **Backend**: Django 6.0
- **API Framework**: Django REST Framework 3.16.1
- **Database**: SQLite3
- **Testing**: pytest 9.0.2, pytest-django 4.11.1
- **Python**: 3.8+

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd Todo_List_Project
```

### 2. Create Virtual Environment

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 6. Run the Development Server

```bash
python manage.py runserver
```

The application will be available at:
- **Web Interface**: http://127.0.0.1:8000/
- **API Endpoint**: http://127.0.0.1:8000/api/tasks/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## API Documentation

### Base URL
```
http://127.0.0.1:8000/api/
```

### Endpoints

#### 1. List All Tasks
- **URL**: `/api/tasks/`
- **Method**: `GET`
- **Query Parameters**:
  - `status`: Filter by status (pending, in_progress, completed, cancelled)
  - `search`: Search in title and description
  - `page`: Page number for pagination (default: 1)
- **Response**: Paginated response with task objects

**Example Request:**
```bash
curl http://127.0.0.1:8000/api/tasks/
```

**Example Response:**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Complete Django Project",
      "status": "in_progress",
      "due_date": "2024-12-31T23:59:59Z",
      "is_overdue": false
    }
  ]
}
```

#### 2. Create a Task
- **URL**: `/api/tasks/`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Request Body**:
```json
{
  "title": "New Task",
  "description": "Task description (optional)",
  "due_date": "2024-12-31T23:59:59Z",
  "status": "pending"
}
```

**Example Request:**
```bash
curl -X POST http://127.0.0.1:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn Django",
    "description": "Complete Django tutorial",
    "status": "pending"
  }'
```

**Example Response:**
```json
{
  "id": 1,
  "title": "Learn Django",
  "description": "Complete Django tutorial",
  "due_date": null,
  "status": "pending",
  "created_at": "2024-12-29T10:00:00Z",
  "updated_at": "2024-12-29T10:00:00Z",
  "is_overdue": false,
  "days_until_due": null
}
```

#### 3. Retrieve a Specific Task
- **URL**: `/api/tasks/{id}/`
- **Method**: `GET`
- **Response**: Single task object with all fields

**Example Request:**
```bash
curl http://127.0.0.1:8000/api/tasks/1/
```

#### 4. Update a Task (Full Update)
- **URL**: `/api/tasks/{id}/`
- **Method**: `PUT`
- **Content-Type**: `application/json`
- **Request Body**: Complete task object

**Example Request:**
```bash
curl -X PUT http://127.0.0.1:8000/api/tasks/1/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated Task",
    "description": "Updated description",
    "status": "completed"
  }'
```

#### 5. Update a Task (Partial Update)
- **URL**: `/api/tasks/{id}/`
- **Method**: `PATCH`
- **Content-Type**: `application/json`
- **Request Body**: Partial task object

**Example Request:**
```bash
curl -X PATCH http://127.0.0.1:8000/api/tasks/1/ \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

#### 6. Delete a Task
- **URL**: `/api/tasks/{id}/`
- **Method**: `DELETE`
- **Response**: 204 No Content

**Example Request:**
```bash
curl -X DELETE http://127.0.0.1:8000/api/tasks/1/
```

#### 7. Get Pending Tasks
- **URL**: `/api/tasks/pending/`
- **Method**: `GET`
- **Response**: Array of pending tasks

**Example Request:**
```bash
curl http://127.0.0.1:8000/api/tasks/pending/
```

#### 8. Get Overdue Tasks
- **URL**: `/api/tasks/overdue/`
- **Method**: `GET`
- **Response**: Array of overdue tasks (tasks with past due dates that are not completed)

**Example Request:**
```bash
curl http://127.0.0.1:8000/api/tasks/overdue/
```

### Task Object Schema

```json
{
  "id": "integer (read-only)",
  "title": "string (required, max 200 chars)",
  "description": "string (optional)",
  "due_date": "datetime (optional, ISO 8601 format)",
  "status": "string (choices: pending, in_progress, completed, cancelled)",
  "created_at": "datetime (read-only)",
  "updated_at": "datetime (read-only)",
  "is_overdue": "boolean (read-only)",
  "days_until_due": "integer or null (read-only)"
}
```

### Status Codes

- `200 OK`: Successful GET, PUT, or PATCH request
- `201 Created`: Successful POST request
- `204 No Content`: Successful DELETE request
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

## Web Interface Usage

### Viewing Tasks
1. Navigate to http://127.0.0.1:8000/
2. View all tasks in a card-based layout
3. Use filters to narrow down tasks by status
4. Use search to find tasks by title or description
5. Navigate through pages using pagination controls

### Creating a Task
1. Click "Add New Task" in the navigation
2. Fill in the task details:
   - **Title** (required)
   - **Description** (optional)
   - **Due Date** (optional, use datetime-local picker)
   - **Status** (default: Pending)
3. Click "Create Task"

### Editing a Task
1. Click the "Edit" button on any task card
2. Update the task details
3. Click "Update Task"

### Deleting a Task
1. Click the "Delete" button on any task card
2. Confirm the deletion in the popup dialog

## Running Tests

The application includes comprehensive tests for models, views, and API endpoints.

### Run All Tests

```bash
pytest
```

### Run Specific Test Files

```bash
# Test models
pytest tasks/tests/test_models.py

# Test API
pytest tasks/tests/test_apis.py

# Test views
pytest tasks/tests/test_views.py
```

### Run Tests with Coverage

```bash
pytest --cov=tasks --cov-report=html
```

### Test Coverage

The test suite includes:
- 13 model tests
- 15 API endpoint tests
- 12 view tests
- **Total: 37 test cases**

All tests use pytest-django framework and are configured in `pytest.ini`.

## Logging

The application implements comprehensive logging:

- **Location**: `django.log` in the project root
- **Levels**: INFO, WARNING, ERROR
- **Handlers**: File handler (django.log) and console handler
- **Coverage**:
  - Task creation, update, and deletion
  - API requests and responses
  - Validation errors
  - Exception handling

**Example log entries:**
```
INFO 2024-12-29 10:00:00 tasks New task created: Complete project (ID: 1)
INFO 2024-12-29 10:05:00 tasks Task updated: Complete project (ID: 1)
INFO 2024-12-29 10:10:00 tasks Task deleted: Complete project (ID: 1)
ERROR 2024-12-29 10:15:00 tasks Validation failed: Empty task title
```

## Exception Handling

The application includes robust exception handling:

1. **Model Level**:
   - Validation errors for empty titles
   - Warning for past due dates
   - Custom clean() method for validation

2. **API Level**:
   - Try-catch blocks in all ViewSet methods
   - Proper HTTP status codes for errors (400, 404, 500)
   - Detailed error messages in JSON responses
   - Http404 exception handling for missing resources

3. **View Level**:
   - Form validation errors
   - 404 handling for missing tasks
   - User-friendly error messages via Django messages framework
   - Exception logging

## Database Schema

### Task Table

| Field | Type | Constraints |
|-------|------|-------------|
| id | Integer | Primary Key, Auto-increment |
| title | Varchar(200) | Not Null |
| description | Text | Nullable |
| due_date | DateTime | Nullable |
| status | Varchar(20) | Not Null, Default: 'pending' |
| created_at | DateTime | Auto-generated |
| updated_at | DateTime | Auto-updated |

### Indexes

- Index on `created_at` (for ordering, descending)
- Index on `status` (for filtering)
- Index on `due_date` (for overdue queries)

### Model Properties

- `is_overdue`: Boolean property that checks if task is overdue (has past due date and is not completed)
- `days_until_due`: Integer property that calculates days until due date (returns None if no due date)

## Project Structure

```
Todo_List_Project/
├── manage.py
├── requirements.txt
├── README.md
├── pytest.ini
├── db.sqlite3
├── django.log
├── todo_project/
│   ├── __init__.py
│   ├── settings.py          # Django settings with logging and REST framework config
│   ├── urls.py               # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
└── tasks/
    ├── __init__.py
    ├── models.py             # Task model definition
    ├── views.py              # API ViewSets and template views
    ├── serializers.py        # DRF serializers (TaskSerializer, TaskListSerializer)
    ├── urls.py               # URL routing for template views
    ├── admin.py              # Admin interface configuration
    ├── apps.py               # App configuration
    ├── tests/
    │   ├── __init__.py
    │   ├── test_models.py    # Model tests (13 tests)
    │   ├── test_apis.py      # API tests (15 tests)
    │   └── test_views.py     # View tests (12 tests)
    └── templates/
        └── tasks/
            ├── base.html         # Base template with navigation
            ├── task_list.html    # Task list view with filtering and pagination
            └── task_form.html    # Task create/edit form
```

## API Features

### Pagination
The API uses Django REST Framework's pagination with a page size of 10 items per page. Responses include:
- `count`: Total number of items
- `next`: URL to next page (null if last page)
- `previous`: URL to previous page (null if first page)
- `results`: Array of task objects for current page

### Filtering
- Filter by status: `GET /api/tasks/?status=pending`
- Search by title/description: `GET /api/tasks/?search=keyword`

### Custom Endpoints
- Pending tasks: `GET /api/tasks/pending/`
- Overdue tasks: `GET /api/tasks/overdue/`

## Deployment Considerations

### Production Settings

Before deploying to production:

1. **Change SECRET_KEY**: Generate a new secret key
2. **Set DEBUG = False**: Disable debug mode
3. **Configure ALLOWED_HOSTS**: Add your domain
4. **Use PostgreSQL/MySQL**: Replace SQLite with production database
5. **Set up static files**: Configure static file serving
6. **Enable HTTPS**: Use SSL certificates
7. **Set up logging**: Configure production logging
8. **Update CORS settings**: If API will be used by external clients

### Environment Variables

Create a `.env` file for sensitive data:
```
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=your-database-url
ALLOWED_HOSTS=yourdomain.com
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is open source and available under the MIT License.

## Authors

- Your Name - Initial work

## Acknowledgments

- Django documentation
- Django REST Framework documentation
- pytest-django documentation

---

**Happy Task Managing!**
