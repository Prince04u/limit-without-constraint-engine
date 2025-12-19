#!/usr/bin/env python3
"""
LWCE API Client Generator
========================

Generate client libraries for multiple programming languages from OpenAPI specification.

This tool automatically generates SDKs for Python, JavaScript, Go, Rust, and Java
from the LWCE OpenAPI specification.

Author: LWCE Core Team
"""

import argparse
import json
import yaml
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, List
import requests


class ClientGenerator:
    """Multi-language client generator for LWCE API"""

    def __init__(self, spec_path: str, output_dir: str):
        self.spec_path = Path(spec_path)
        self.output_dir = Path(output_dir)
        self.spec_data = self._load_spec()

    def _load_spec(self) -> Dict[str, Any]:
        """Load OpenAPI specification"""
        if self.spec_path.suffix.lower() in ['.yaml', '.yml']:
            with open(self.spec_path, 'r') as f:
                return yaml.safe_load(f)
        else:
            with open(self.spec_path, 'r') as f:
                return json.load(f)

    def generate_all_clients(self) -> None:
        """Generate client libraries for all supported languages"""
        print("🚀 Generating LWCE API clients...")

        self.generate_python_client()
        self.generate_javascript_client()
        self.generate_go_client()
        self.generate_rust_client()
        self.generate_java_client()

        print("✅ All client libraries generated successfully!")

    def generate_python_client(self) -> None:
        """Generate Python client using OpenAPI Generator"""
        print("🐍 Generating Python client...")

        output_dir = self.output_dir / "python"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "npx", "@openapitools/openapi-generator-cli", "generate",
            "-i", str(self.spec_path),
            "-g", "python",
            "-o", str(output_dir),
            "--additional-properties",
            "packageName=lwce_client_openapi,projectName=lwce-client-openapi,"
            "packageVersion=10.0.0,packageUrl=https://lwce.engine"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Python client generation failed: {result.stderr}")
            return

        print("✅ Python client generated")

    def generate_javascript_client(self) -> None:
        """Generate JavaScript/TypeScript client"""
        print("🟨 Generating JavaScript/TypeScript client...")

        output_dir = self.output_dir / "javascript"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "npx", "@openapitools/openapi-generator-cli", "generate",
            "-i", str(self.spec_path),
            "-g", "typescript-axios",
            "-o", str(output_dir),
            "--additional-properties",
            "npmName=@lwce/client,npmVersion=10.0.0,"
            "supportsES6=true,withInterfaces=true,withSeparateModelsAndApi=true"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ JavaScript client generation failed: {result.stderr}")
            return

        print("✅ JavaScript/TypeScript client generated")

    def generate_go_client(self) -> None:
        """Generate Go client"""
        print("🔵 Generating Go client...")

        output_dir = self.output_dir / "go"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "npx", "@openapitools/openapi-generator-cli", "generate",
            "-i", str(self.spec_path),
            "-g", "go",
            "-o", str(output_dir),
            "--additional-properties",
            "packageName=lwce,packageVersion=10.0.0,"
            "isGoSubmodule=true,withGoCodegenComment=true"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Go client generation failed: {result.stderr}")
            return

        print("✅ Go client generated")

    def generate_rust_client(self) -> None:
        """Generate Rust client"""
        print("🦀 Generating Rust client...")

        output_dir = self.output_dir / "rust"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "npx", "@openapitools/openapi-generator-cli", "generate",
            "-i", str(self.spec_path),
            "-g", "rust",
            "-o", str(output_dir),
            "--additional-properties",
            "packageName=lwce-client,packageVersion=10.0.0,"
            "supportAsync=true,withSerde=true"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Rust client generation failed: {result.stderr}")
            return

        print("✅ Rust client generated")

    def generate_java_client(self) -> None:
        """Generate Java client"""
        print("☕ Generating Java client...")

        output_dir = self.output_dir / "java"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "npx", "@openapitools/openapi-generator-cli", "generate",
            "-i", str(self.spec_path),
            "-g", "java",
            "-o", str(output_dir),
            "--additional-properties",
            "groupId=engine.lwce,artifactId=lwce-client,"
            "artifactVersion=10.0.0,apiPackage=engine.lwce.api,"
            "modelPackage=engine.lwce.model,invokerPackage=engine.lwce.invoker"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Java client generation failed: {result.stderr}")
            return

        print("✅ Java client generated")

    def validate_spec(self) -> bool:
        """Validate OpenAPI specification"""
        print("🔍 Validating OpenAPI specification...")

        try:
            # Basic structure validation
            required_fields = ['openapi', 'info', 'paths']
            for field in required_fields:
                if field not in self.spec_data:
                    print(f"❌ Missing required field: {field}")
                    return False

            # Version validation
            if not self.spec_data['openapi'].startswith('3.'):
                print("❌ OpenAPI version must be 3.x")
                return False

            # Paths validation
            if not self.spec_data.get('paths'):
                print("❌ No API paths defined")
                return False

            print("✅ OpenAPI specification is valid")
            return True

        except Exception as e:
            print(f"❌ Specification validation failed: {e}")
            return False

    def generate_documentation(self) -> None:
        """Generate API documentation from specification"""
        print("📚 Generating API documentation...")

        docs_dir = self.output_dir / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)

        # Generate HTML documentation
        html_content = self._generate_html_docs()
        (docs_dir / "api.html").write_text(html_content)

        # Generate Markdown documentation
        md_content = self._generate_markdown_docs()
        (docs_dir / "api.md").write_text(md_content)

        # Generate Postman collection
        postman_content = self._generate_postman_collection()
        (docs_dir / "lwce-api.postman_collection.json").write_text(
            json.dumps(postman_content, indent=2)
        )

        print("✅ API documentation generated")

    def _generate_html_docs(self) -> str:
        """Generate HTML API documentation"""
        spec = self.spec_data
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{spec['info']['title']} - API Documentation</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .endpoint {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .method {{ font-weight: bold; color: #007acc; }}
        .method.GET {{ color: #28a745; }}
        .method.POST {{ color: #ffc107; }}
        .method.PUT {{ color: #fd7e14; }}
        .method.DELETE {{ color: #dc3545; }}
    </style>
</head>
<body>
    <h1>{spec['info']['title']}</h1>
    <p><strong>Version:</strong> {spec['info']['version']}</p>
    <p>{spec['info']['description']}</p>

    <h2>Endpoints</h2>
"""

        for path, methods in spec['paths'].items():
            for method, details in methods.items():
                html += f"""
    <div class="endpoint">
        <span class="method {method}">{method}</span>
        <strong>{path}</strong>
        <p>{details.get('summary', 'No description')}</p>
    </div>
"""

        html += """
</body>
</html>
"""
        return html

    def _generate_markdown_docs(self) -> str:
        """Generate Markdown API documentation"""
        spec = self.spec_data
        md = f"""# {spec['info']['title']}

**Version:** {spec['info']['version']}

{spec['info']['description']}

## Endpoints

"""

        for path, methods in spec['paths'].items():
            for method, details in methods.items():
                md += f"### {method.upper()} {path}\n\n"
                md += f"{details.get('summary', 'No description')}\n\n"
                if 'description' in details:
                    md += f"{details['description']}\n\n"
                md += "\n"

        return md

    def _generate_postman_collection(self) -> Dict[str, Any]:
        """Generate Postman collection from OpenAPI spec"""
        spec = self.spec_data

        collection = {
            "info": {
                "name": f"{spec['info']['title']} API",
                "description": spec['info']['description'],
                "version": spec['info']['version']
            },
            "item": [],
            "variable": [
                {
                    "key": "baseUrl",
                    "value": spec['servers'][0]['url'] if spec.get('servers') else "https://api.lwce.engine/v1"
                }
            ]
        }

        for path, methods in spec['paths'].items():
            for method, details in methods.items():
                item = {
                    "name": details.get('summary', f"{method.upper()} {path}"),
                    "request": {
                        "method": method.upper(),
                        "header": [
                            {
                                "key": "Content-Type",
                                "value": "application/json"
                            }
                        ],
                        "url": {
                            "raw": "{{baseUrl}}" + path,
                            "host": ["{{baseUrl}}"],
                            "path": path.split('/')[1:]
                        }
                    }
                }

                if 'requestBody' in details:
                    # Add example body if available
                    pass

                collection['item'].append(item)

        return collection


def main():
    parser = argparse.ArgumentParser(description="Generate LWCE API clients")
    parser.add_argument(
        "--spec",
        default="./specs/openapi.yaml",
        help="Path to OpenAPI specification file"
    )
    parser.add_argument(
        "--output",
        default="./clients",
        help="Output directory for generated clients"
    )
    parser.add_argument(
        "--languages",
        nargs="+",
        choices=["python", "javascript", "go", "rust", "java", "all"],
        default=["all"],
        help="Programming languages to generate clients for"
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate the specification"
    )
    parser.add_argument(
        "--docs-only",
        action="store_true",
        help="Only generate documentation"
    )

    args = parser.parse_args()

    generator = ClientGenerator(args.spec, args.output)

    if args.validate_only:
        success = generator.validate_spec()
        sys.exit(0 if success else 1)

    if args.docs_only:
        generator.generate_documentation()
        return

    # Validate spec first
    if not generator.validate_spec():
        sys.exit(1)

    # Generate clients
    if "all" in args.languages:
        generator.generate_all_clients()
    else:
        for lang in args.languages:
            if lang == "python":
                generator.generate_python_client()
            elif lang == "javascript":
                generator.generate_javascript_client()
            elif lang == "go":
                generator.generate_go_client()
            elif lang == "rust":
                generator.generate_rust_client()
            elif lang == "java":
                generator.generate_java_client()

    # Generate documentation
    generator.generate_documentation()

    print("🎉 LWCE API client generation complete!")


if __name__ == "__main__":
    main()
