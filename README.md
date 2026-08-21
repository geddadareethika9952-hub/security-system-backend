\# Security System Backend



Secure backend implementation developed for the FOSSEE Osdag screening task.



This project contains two backend implementations:



1\. FastAPI + PostgreSQL

2\. FastAPI + Appwrite



Both backends implement secure user authentication, authorization, file upload, file download, file deletion, and per-user file access control.
---



\## FastAPI + PostgreSQL Backend



The first implementation uses FastAPI with PostgreSQL for persistent database storage.



\### Main Features



\- User registration

\- Secure password hashing

\- OAuth2 password-based login

\- JWT bearer authentication

\- Protected user profile

\- Logout with token blacklisting

\- Login attempt limiting

\- Secure file upload

\- File type validation

\- Filename sanitization

\- Path traversal protection

\- File listing

\- Secure file download

\- Secure file deletion

\- Per-user file ownership protection



\### Run the Backend



```cmd

cd fastapi-backend

venv\\Scripts\\activate

uvicorn app.main:app --reload --port 8000
---



\## Appwrite Backend



The second implementation uses FastAPI with Appwrite services.



Appwrite is used for:



\- User management

\- Authentication and sessions

\- File storage

\- File metadata storage



\### Main Features



\- User registration

\- Email and password login

\- Session-based authentication

\- Protected user profile

\- Secure file upload

\- User-specific file listing

\- Secure file download

\- Secure file deletion

\- File ownership verification

\- Logout and session deletion



\### Run the Backend



```cmd

cd appwrite-backend

venv\\Scripts\\activate

uvicorn app.main:app --reload --port 8001
---



\## HTML Test Client



The provided HTML test client is integrated with both backend implementations.



File location:



`fastapi-backend/index.html`



The client allows switching between:



\- FastAPI + PostgreSQL

\- Appwrite Backend



The Base URL changes automatically:



`FastAPI + PostgreSQL -> http://127.0.0.1:8000`



`Appwrite Backend -> http://127.0.0.1:8001`



The test client supports:



\- User registration

\- Login

\- Logout

\- Authenticated user profile

\- File upload

\- File listing

\- File retrieval/download

\- File deletion

\- Bearer token authentication



The client sends the appropriate request format depending on the selected backend.
---



\## API Endpoints



\### User Endpoints



\- POST /users/register

\- POST /users/login

\- POST /users/logout

\- GET /users/me



\### File Endpoints



\- POST /files/upload

\- GET /files/

\- GET /files/{file\_id}

\- DELETE /files/{file\_id}



The FastAPI + PostgreSQL backend also provides:



\- GET /files/{file\_id}/download



\---



\## Security Features



The project implements multiple security controls:



\- Secure password hashing

\- OAuth2/JWT bearer authentication

\- Protected API endpoints

\- Login attempt limiting

\- Invalid token rejection

\- Logout token/session invalidation

\- Per-user file isolation

\- File ownership validation

\- File extension validation

\- Filename sanitization

\- Path traversal protection

\- Generic authentication error messages



Authentication alone does not give a user access to every file. File ownership is checked before protected file operations.
---



\## Environment Variables



Sensitive configuration is stored in `.env` files and is not committed to Git.



Configuration includes values such as:



\- PostgreSQL database connection

\- JWT secret key

\- Appwrite endpoint

\- Appwrite project ID

\- Appwrite API key

\- Appwrite database ID

\- Appwrite table ID

\- Appwrite storage bucket ID



Virtual environments, `.env` files, cache files, and other unnecessary local files are excluded using `.gitignore`.



\---



\## Automated Testing



Automated tests are implemented using pytest.



\### FastAPI + PostgreSQL



Run:



`python -m pytest -v`



Test result:



`19 passed`



\### Appwrite Backend



Run:



`python -m pytest -v`



Test result:



`24 passed`



\### Total Automated Tests



`43 tests passed`



The tests cover authentication, authorization, invalid credentials, protected endpoints, file upload, file download, file deletion, file ownership, invalid file types, path traversal protection, token security, logout behavior, and Appwrite integration.
---



\## Multi-User Security



The system enforces per-user file access control.



Each uploaded file is associated with its authenticated owner. Before a file is accessed or deleted, the backend verifies that the current authenticated user owns that file.



This prevents one user from accessing another user's private files.



The FastAPI test suite includes a dedicated security test:



`test\_user\_b\_cannot\_access\_user\_a\_file`



The Appwrite implementation also associates stored file metadata with the authenticated Appwrite user ID and verifies ownership during protected file operations.



\---



\## Manual Verification



Both backend implementations were manually tested using the HTML test client.



\### FastAPI + PostgreSQL



\- Register - Passed

\- Login - Passed

\- GET /users/me - Passed

\- File listing - Passed

\- File upload - Passed

\- File details - Passed

\- File download - Passed

\- File deletion - Passed

\- Logout - Passed



\### Appwrite Backend



\- Register - Passed

\- Login - Passed

\- GET /users/me - Passed

\- File listing - Passed

\- File upload - Passed

\- File download - Passed

\- File deletion - Passed

\- Logout - Passed

\- Protected request after logout - 401 Unauthorized
---



\## Technology Stack



\- Python

\- FastAPI

\- PostgreSQL

\- SQLAlchemy

\- Appwrite

\- OAuth2

\- JWT Authentication

\- Uvicorn

\- pytest

\- HTML, CSS and JavaScript



\---



\## Project Structure



The two implementations are maintained separately:



\- `fastapi-backend/` - FastAPI + PostgreSQL implementation

\- `appwrite-backend/` - FastAPI + Appwrite implementation



The provided HTML test client is located inside `fastapi-backend/` and can communicate with either backend.



\---



\## Conclusion



This project demonstrates secure authentication, authorization and file management using two backend approaches.



The FastAPI + PostgreSQL implementation provides custom database, JWT authentication and local file security.



The Appwrite implementation provides similar functionality using Appwrite authentication, database and storage services.



Both implementations enforce authentication and per-user file ownership controls and have been verified using automated tests and the provided HTML test client.


