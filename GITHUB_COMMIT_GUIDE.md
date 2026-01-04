# GitHub Commit Guide

## Commit Strategy for Refactoring

This guide outlines the commit strategy for the refactoring process, ensuring clear and descriptive commits that document the use of AI tools.

## Commit Message Format

### Standard Format
```
<type>: <description>

[Optional body explaining what and why]

Refactoring with [AI Tool Name]
```

### Types
- `feat`: New feature
- `refactor`: Code refactoring
- `test`: Adding tests
- `docs`: Documentation
- `fix`: Bug fix
- `chore`: Maintenance tasks

## Required Commits

### 1. Initial State Commit
```bash
git add .
git commit -m "Initial commit: Original codebase before refactoring"
```

### 2. SQLAlchemy ORM Migration
```bash
git add db_models.py database_orm.py
git commit -m "refactor: Migrate database layer to SQLAlchemy ORM

- Replace raw SQL queries with SQLAlchemy ORM models
- Add db_models.py with User, FileUpload, CSVData, Document, Event models
- Create database_orm.py with session management
- Improve type safety and code maintainability

Refactoring with AI (Claude/ChatGPT)"
```

### 3. Documentation Improvements
```bash
git add .
git commit -m "docs: Add comprehensive docstrings and type hints

- Add detailed docstrings to all functions and classes
- Document parameters, return types, and exceptions
- Add type hints throughout codebase
- Improve code readability and maintainability

Refactoring with AI (Claude/ChatGPT)"
```

### 4. Unit Tests
```bash
git add tests/
git commit -m "test: Add comprehensive unit test suite

- Create test structure with pytest
- Add 10+ tests for auth module
- Add 10+ tests for database operations
- Add 10+ tests for API endpoints
- Add 10+ tests for AI service
- Add 10+ tests for S3 service
- Add 10+ tests for CSV validator
- Add 10+ tests for event logger
- Achieve high test coverage

Refactoring with AI (Claude/ChatGPT)"
```

### 5. Code Structure Improvements
```bash
git add .
git commit -m "refactor: Improve code structure and modularity

- Implement repository pattern for database access
- Improve error handling and logging
- Add design patterns for better code organization
- Enhance code reusability

Refactoring with AI (Claude/ChatGPT)"
```

## Best Practices

1. **Commit Frequently**: Make small, focused commits
2. **Clear Messages**: Write descriptive commit messages
3. **Include AI Tool**: Always mention which AI tool was used
4. **Test Before Commit**: Ensure tests pass before committing
5. **Document Changes**: Explain what changed and why

## Example Workflow

```bash
# 1. Stage changes
git add <files>

# 2. Commit with message
git commit -m "refactor: <description>

<detailed explanation>

Refactoring with [AI Tool Name]"

# 3. Push to GitHub
git push origin main
```

## Commit Checklist

Before each commit:
- [ ] Code is tested and working
- [ ] Tests pass (if applicable)
- [ ] Documentation is updated
- [ ] Commit message follows format
- [ ] AI tool is mentioned in commit message
- [ ] Changes are focused and logical

