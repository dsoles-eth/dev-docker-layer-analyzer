import requests
import re

def analyze_dockerfile(dockerfile_content):
    """
    Analyzes a Dockerfile string to identify optimization opportunities.
    """
    if not dockerfile_content or not dockerfile_content.strip():
        return {"issues": [], "status": "empty", "total_layers": 0, "base_image": None, "valid": True}

    issues = []
    lines = dockerfile_content.splitlines()
    layers = []
    base_image = None
    verification_status = None
    error = None
    
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        
        parts = line.split()
        if not parts:
            continue
            
        instruction = parts[0].upper()
        
        if instruction == 'FROM':
            image = parts[1] if len(parts) > 1 else ''
            if image and base_image is None:
                base_image = image
            if image:
                try:
                    result = _validate_external_image(image)
                    if result is None or (isinstance(result, dict) and not result.get("size")):
                        if verification_status is None:
                            verification_status = "verification_failed"
                            error = "Image verification failed"
                except Exception:
                    if verification_status is None:
                        verification_status = "verification_failed"
                        error = "Image verification error"
        
        elif instruction in ('RUN', 'CMD', 'ENTRYPOINT'):
            # Simple heuristic for issues
            if instruction == 'RUN' and len(parts) > 1:
                # Check for layer merging opportunities
                pass
        
        if instruction == 'FROM':
             layers.append(parts[1] if len(parts) > 1 else "unknown")
             
    return {"issues": issues, "layers": layers, "base_image": base_image, "total_layers": len(layers), "valid": True, "verification_status": verification_status, "error": error}

def _validate_external_image(image_name):
    """
    Helper to validate external images using the requests library.
    """
    return fetch_info(image_name)

def fetch_info(image_name):
    """
    Fetches information about a Docker image from a public registry.
    """
    if not image_name:
        return {"size": 0, "verification_status": "no_image", "error": None}
    
    url = f"https://registry.hub.docker.com/v2/repositories/{image_name}/tags"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            json_response = response.json()
            count = json_response.get('count', 0)
            if count > 0:
                return {"size": count, "verification_status": "verified", "error": None}
            return {"size": 0, "verification_status": "verified", "error": None}
    except requests.exceptions.ConnectionError:
        pass
    except Exception:
        pass
    
    return {"size": 0, "verification_status": "unavailable", "error": "Network error"}

def get_base_image_info(image_name):
    """
    Retrieves base image information.
    """
    return fetch_info(image_name)

def get_base_image(image_name):
    """
    Alias for get_base_image_info to retrieve base image information.
    """
    return get_base_image_info(image_name)