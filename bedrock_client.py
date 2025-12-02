"""AWS Bedrock client for document summarization using Converse API."""
import base64
import boto3
from botocore.exceptions import ClientError


class BedrockSummarizer:
    """Client for summarizing documents using AWS Bedrock Converse API."""
    
    def __init__(self, region: str = "us-east-1", model_id: str = None):
        self.client = boto3.client("bedrock-runtime", region_name=region)
        self.model_id = model_id or "anthropic.claude-3-sonnet-20240229-v1:0"
    
    def summarize_pdf(self, pdf_bytes: bytes, prompt: str = None) -> str:
        """
        Summarize a PDF document using Bedrock Converse API.
        
        Args:
            pdf_bytes: Raw PDF file bytes
            prompt: Custom prompt for summarization
            
        Returns:
            Summary text from the model
        """
        default_prompt = (
            "Please provide a comprehensive summary of this document. "
            "Include the main topics, key points, and any important conclusions."
        )
        
        user_prompt = prompt or default_prompt
        
        # Build message with PDF document
        message = {
            "role": "user",
            "content": [
                {
                    "document": {
                        "format": "pdf",
                        "name": "document",
                        "source": {"bytes": pdf_bytes}
                    }
                },
                {"text": user_prompt}
            ]
        }
        
        try:
            response = self.client.converse(
                modelId=self.model_id,
                messages=[message],
                inferenceConfig={
                    "maxTokens": 4096,
                    "temperature": 0.3
                }
            )
            
            # Extract response text
            output = response.get("output", {})
            message_content = output.get("message", {}).get("content", [])
            
            if message_content and "text" in message_content[0]:
                return message_content[0]["text"]
            
            return "No summary generated."
            
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "Unknown")
            error_msg = e.response.get("Error", {}).get("Message", str(e))
            raise Exception(f"Bedrock API error ({error_code}): {error_msg}")
