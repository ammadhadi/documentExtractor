# Documentation Standards

## Overview
This document defines the documentation standards for all code in the project.

## Function Documentation Template

```python
def function_name(param1: Type, param2: Type) -> ReturnType:
    """
    Brief description of what the function does.
    
    This function performs [specific action] and returns [what it returns].
    It handles [edge cases or special conditions].
    
    Args:
        param1 (Type): Description of param1. Include constraints, formats, examples.
        param2 (Type): Description of param2. Include constraints, formats, examples.
        
    Returns:
        ReturnType: Description of return value. Include structure, possible values.
        
    Raises:
        ExceptionType: When and why this exception is raised.
        
    Example:
        >>> result = function_name("example", 123)
        >>> print(result)
        "expected output"
        
    Notes:
        - Important implementation details
        - Performance considerations
        - Side effects
    """
```

## Class Documentation Template

```python
class ClassName:
    """
    Brief description of the class.
    
    This class represents [what it represents] and provides [main functionality].
    It is used for [use cases].
    
    Attributes:
        attr1 (Type): Description of attribute.
        attr2 (Type): Description of attribute.
        
    Methods:
        method1(): Description of method.
        method2(): Description of method.
        
    Example:
        >>> obj = ClassName(param1, param2)
        >>> obj.method1()
        "result"
    """
```

## API Endpoint Documentation Template

```python
@router.post("/endpoint", response_model=ResponseModel, tags=["Tag"])
async def endpoint_name(
    param: ParamType = ...,
    current_user: dict = Depends(get_current_user)
):
    """
    Endpoint description.
    
    This endpoint [what it does]. It requires [requirements] and returns [response].
    
    Parameters:
        param (ParamType): Description. Include validation rules, examples.
        current_user (dict): Authenticated user information (from dependency).
        
    Request Body:
        Description of request body structure and required fields.
        
    Response:
        ResponseModel: Description of response structure.
        
    Status Codes:
        200: Success - Description
        400: Bad Request - Description
        401: Unauthorized - Description
        500: Internal Server Error - Description
        
    Example Request:
        ```json
        {
            "param": "value"
        }
        ```
        
    Example Response:
        ```json
        {
            "result": "data"
        }
        ```
        
    Raises:
        HTTPException: When and why exceptions are raised.
    """
```

## Module Documentation Template

```python
"""
Module name and purpose.

This module provides [main functionality]. It includes:
- Feature 1
- Feature 2
- Feature 3

Classes:
    Class1: Description
    Class2: Description

Functions:
    function1(): Description
    function2(): Description

Example:
    Basic usage example

Notes:
    Important notes about the module
"""
```

## Type Hints

All functions must include type hints:

```python
def function_name(param1: str, param2: int, param3: Optional[dict] = None) -> Dict[str, Any]:
    """Function with complete type hints."""
    pass
```

## Required Documentation

Every function/class must document:
1. **What it does**: Clear description
2. **Parameters**: Type, description, constraints
3. **Return value**: Type, structure, possible values
4. **Exceptions**: What can go wrong
5. **Examples**: Usage examples when helpful

