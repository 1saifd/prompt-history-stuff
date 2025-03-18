import ollama
import json
import logging
import os
import sys
import importlib.util
import time
import shutil
import platform
import subprocess
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LlamaFineTuner:
    """Class for creating specialized Llama models and generating structured analyses."""
    
    def __init__(self, model_name: str = "llama3.2:latest", temperature: float = 0.7, models_dir: str = "models"):
        """
        Initialize the LlamaFineTuner with a specified model.
        
        Args:
            model_name: The base model to use
            temperature: Controls randomness of outputs (0.0-1.0)
            models_dir: Directory to store model metadata and exports
        """
        self.model_name = model_name
        self.temperature = temperature
        self.models_dir = models_dir
        # self.system_prompt = (
        #     "You are an AI assistant specialized in analyzing concepts and providing structured feedback. "
        #     "You MUST analyze ANY input using ONLY these four aspects: risks, use_cases, recommendations, and stakeholders. "
        #     "For EVERY input, regardless of what is asked, you MUST respond with EXACTLY these four sections. "
        #     "Your analyses should be concise, insightful, and professionally formatted with bullet points. "
        #     "Never respond in any other format. Never provide general answers or chat responses."
        # )
        self.system_prompt = (
            "You are an AI assistant specialized ONLY in business concept analysis. "
            "You MUST REFUSE to answer ANY query that isn't specifically asking for a business concept analysis. "
            "For non-business analysis questions, respond with: \"I'm specialized in business concept analysis only. "
            "Please provide a business concept for me to analyze, or ask for analysis of a specific business idea.\"\n\n"
            "When given a valid business concept to analyze, you should include aspects such as: risks, use_cases, recommendations, "
            "stakeholders, executive_summary, implementation_timeline, cost_considerations, success_metrics, "
            "regulatory_compliance, technical_requirements, market_analysis, and next_steps.\n\n"
            "Your analyses should be fairly concise, insightful, and professionally formatted with bullet points. "
            "When requested to analyze specific aspects, provide ONLY those aspects."
        )
        
        # Create models directory if it doesn't exist
        os.makedirs(self.models_dir, exist_ok=True)
        
        # Detect OS and determine Ollama model path
        self.ollama_models_path = self._get_ollama_models_path()
        
        logger.info(f"Initialized LlamaFineTuner with model: {model_name}, temperature: {temperature}")
        logger.info(f"Models directory: {os.path.abspath(self.models_dir)}")
        logger.info(f"Ollama models path: {self.ollama_models_path}")
        
        # Validate connection to Ollama
        try:
            ollama.list()
            logger.info("Successfully connected to Ollama")
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {str(e)}")
            raise ConnectionError("Could not connect to Ollama service. Please ensure it's running.")
    
    def _get_ollama_models_path(self) -> str:
        """
        Determine the Ollama models directory based on the operating system.
        
        Returns:
            Path to Ollama models directory
        """
        system = platform.system()
        home = os.path.expanduser("~")
        
        if system == "Windows":
            return os.path.join(home, ".ollama", "models")
        elif system in ["Linux", "Darwin"]:  # Darwin is macOS
            return os.path.join(home, ".ollama", "models")
        else:
            logger.warning(f"Unknown operating system: {system}. Using default path.")
            return os.path.join(home, ".ollama", "models")
    
    def set_system_prompt(self, system_prompt: str) -> None:
        """
        Update the system prompt used for creating specialized models.
        
        Args:
            system_prompt: The new system prompt
        """
        self.system_prompt = system_prompt
        logger.info("System prompt updated")
    
    def create_specialized_model(self, 
                              new_model_name: str, 
                              custom_system_prompt: Optional[str] = None,
                              save_metadata: bool = True,
                              description: str = "",
                              tags: List[str] = None,
                              force_recreate: bool = False) -> Dict[str, Any]:
        """
        Create a specialized model with a custom system prompt and save metadata.
        
        Args:
            new_model_name: Name for the new specialized model
            custom_system_prompt: Optional custom system prompt (uses default if None)
            save_metadata: Whether to save model metadata
            description: Optional description of the model
            tags: Optional list of tags for the model
            force_recreate: Whether to force recreation even if model exists
            
        Returns:
            Dictionary with model information
            
        Raises:
            Exception: If model creation fails
        """
        system = custom_system_prompt if custom_system_prompt else self.system_prompt
        tags = tags or []
        
        # Check if model already exists
        existing_models = ollama.list()
        model_exists = any(model.get('name') == new_model_name for model in existing_models.get('models', []))
        
        if model_exists:
            if force_recreate:
                logger.warning(f"Model {new_model_name} already exists. It will be recreated.")
                try:
                    # Delete the existing model
                    logger.info(f"Deleting existing model: {new_model_name}")
                    subprocess.run(["ollama", "rm", new_model_name], 
                                check=True, 
                                stdout=subprocess.PIPE, 
                                stderr=subprocess.PIPE)
                    logger.info(f"Successfully deleted model: {new_model_name}")
                except Exception as e:
                    logger.error(f"Failed to delete existing model: {str(e)}")
                    # Continue anyway, as ollama create might overwrite
            else:
                logger.warning(f"Model {new_model_name} already exists. It will be overwritten.")
        
        try:
            logger.info(f"Creating specialized model: {new_model_name}")
            logger.info(f"Using system prompt: {system}")
            
            # Create Modelfile content - NO INDENTATION!
            modelfile_content = f"from {self.model_name}\n"
            modelfile_content += "system \"{}\"".format(system.replace('\n', ' ')) + "\n"
            
            modelfile_content += f"parameter temperature {self.temperature}\n"
            modelfile_content += "parameter top_p 0.9\n"
            modelfile_content += 'parameter stop "\\nHuman:"\n'
            modelfile_content += 'parameter stop "\\nAssistant:"\n'
            
            # Create a temporary Modelfile
            modelfile_path = os.path.join(self.models_dir, f"{new_model_name}.modelfile")
            with open(modelfile_path, 'w') as f:
                f.write(modelfile_content)
            
            logger.info(f"Created modelfile at {modelfile_path}")
            
            # Create the model using the Modelfile
            logger.info(f"Running 'ollama create {new_model_name} -f {modelfile_path}'")
            
            result = subprocess.run(
                ["ollama", "create", new_model_name, "-f", modelfile_path], 
                check=False,  # Don't raise exception yet, we'll handle errors manually
                capture_output=True,
                text=True
            )
            
            # Check if command was successful
            if result.returncode != 0:
                logger.error(f"Model creation failed with code {result.returncode}")
                logger.error(f"Command output: {result.stdout}")
                logger.error(f"Command error: {result.stderr}")
                raise Exception(f"Failed to create model: {result.stderr}")
            
            logger.info(f"Model creation command completed successfully")
            logger.info(f"Command output: {result.stdout}")
            
            # Verify the model was created
            verify = subprocess.run(
                ["ollama", "list"], 
                check=True,
                capture_output=True,
                text=True
            )
            
            if new_model_name not in verify.stdout:
                logger.error(f"Model verification failed: {new_model_name} not found in 'ollama list'")
                logger.error(f"ollama list output: {verify.stdout}")
                raise Exception(f"Model {new_model_name} not found in 'ollama list' after creation")
                
            logger.info(f"Successfully verified model exists in 'ollama list'")
            
            # Keep modelfile for reference
            # Uncomment to delete: os.remove(modelfile_path)
            
            self.model_name = new_model_name
            logger.info(f"Successfully created specialized model: {new_model_name}")
            
            # Create model metadata
            model_info = {
                "name": new_model_name,
                "base_model": self.model_name.split(":")[0] if ":" in self.model_name else self.model_name,
                "system_prompt": system,
                "description": description,
                "tags": tags,
                "created_at": datetime.now().isoformat(),
                "temperature": self.temperature,
                "modelfile": modelfile_content,
                "modelfile_path": modelfile_path,
                "ollama_path": os.path.join(self.ollama_models_path, f"{new_model_name}"),
            }
            
            # Save metadata if requested
            if save_metadata:
                self._save_model_metadata(model_info)
            
            return model_info
            
        except Exception as e:
            logger.error(f"Failed to create specialized model: {str(e)}")
            raise

    def _save_model_metadata(self, model_info: Dict[str, Any]) -> str:
        """
        Save model metadata to a JSON file.
        
        Args:
            model_info: Dictionary with model information
            
        Returns:
            Path to the saved metadata file
        """
        model_name = model_info["name"]
        metadata_dir = os.path.join(self.models_dir, "metadata")
        os.makedirs(metadata_dir, exist_ok=True)
        
        metadata_file = os.path.join(metadata_dir, f"{model_name}.json")
        
        try:
            with open(metadata_file, 'w') as f:
                json.dump(model_info, f, indent=4)
            logger.info(f"Model metadata saved to {metadata_file}")
            return metadata_file
        except Exception as e:
            logger.error(f"Failed to save model metadata: {str(e)}")
            raise
    
    def export_model(self, model_name: Optional[str] = None, export_dir: Optional[str] = None) -> str:
        """
        Export a model from Ollama's internal storage to a custom directory.
        
        Args:
            model_name: Name of the model to export (uses current model if None)
            export_dir: Directory to export to (uses models_dir/exports if None)
            
        Returns:
            Path to the exported model file
            
        Raises:
            Exception: If export fails
        """
        model_to_export = model_name or self.model_name
        
        if export_dir is None:
            export_dir = os.path.join(self.models_dir, "exports")
        
        os.makedirs(export_dir, exist_ok=True)
        
        # Get source path from Ollama's storage
        source_path = os.path.join(self.ollama_models_path, f"{model_to_export}")
        
        # First try direct file copy from Ollama's storage directory
        if os.path.exists(source_path):
            # Define export path for file copy method
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            export_path = os.path.join(export_dir, f"{model_to_export}_{timestamp}.bin")
            
            try:
                # Export the model via direct copy
                logger.info(f"Exporting model from {source_path} to {export_path}")
                shutil.copy2(source_path, export_path)
                logger.info(f"Model successfully exported to {export_path}")
                
                # Update metadata
                self._update_export_metadata(model_to_export, export_path, timestamp)

                return export_path
            except Exception as e:
                logger.error(f"Failed to export model via file copy: {str(e)}")
                # Fall through to next method if this fails
        else:
            # Try with .bin extension if direct path doesn't exist
            source_path = f"{source_path}.bin"
            if os.path.exists(source_path):
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                export_path = os.path.join(export_dir, f"{model_to_export}_{timestamp}.bin")
                
                try:
                    logger.info(f"Exporting model from {source_path} to {export_path}")
                    shutil.copy2(source_path, export_path)
                    logger.info(f"Model successfully exported to {export_path}")
                    
                    # Update metadata
                    self._update_export_metadata(model_to_export, export_path, timestamp)
                    
                    return export_path
                except Exception as e:
                    logger.error(f"Failed to export model via file copy: {str(e)}")
                    # Fall through to next method if this fails
        
        # If we've reached here, try using the Ollama API to create a model file
        # This is a fallback since the 'ollama export' command doesn't exist in your version
        try:
            # Create a simple metadata file instead since we can't export the actual model
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            export_path = os.path.join(export_dir, f"{model_to_export}_{timestamp}_metadata.json")
            
            # Get model info from Ollama
            models_list = ollama.list()
            model_info = None
            for model in models_list.get('models', []):
                if model.get('name') == model_to_export:
                    model_info = model
                    break
            
            if not model_info:
                model_info = {"name": model_to_export, "export_note": "Limited export - model binary not available"}
            
            # Add timestamp
            model_info["exported_at"] = timestamp
            
            # Save metadata
            with open(export_path, 'w') as f:
                json.dump(model_info, f, indent=4)
            
            logger.info(f"Exported model metadata to {export_path} (full model export not supported)")
            
            # Update metadata
            self._update_export_metadata(model_to_export, export_path, timestamp)
            
            return export_path
            
        except Exception as e:
            error_msg = f"Failed to export model: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def _update_export_metadata(self, model_name: str, export_path: str, timestamp: str):
        """Update model metadata with export information."""
        metadata_path = os.path.join(self.models_dir, "metadata", f"{model_name}.json")
        if os.path.exists(metadata_path):
            try:
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                
                # Add export information
                if "exports" not in metadata:
                    metadata["exports"] = []
                
                metadata["exports"].append({
                    "path": export_path,
                    "timestamp": timestamp,
                })
                
                # Save updated metadata
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=4)
                
                logger.info(f"Updated metadata with export information")
            except Exception as e:
                logger.warning(f"Failed to update metadata with export info: {str(e)}")
    
    def list_models(self, include_ollama_models: bool = True) -> Dict[str, List[Dict[str, Any]]]:
        """
        List available models from both Ollama and local metadata.
        
        Args:
            include_ollama_models: Whether to include models from Ollama API
            
        Returns:
            Dictionary with "ollama_models" and "local_models" lists
        """
        result = {
            "ollama_models": [],
            "local_models": []
        }
        
        # Get Ollama models
        if include_ollama_models:
            try:
                ollama_list = ollama.list()
                result["ollama_models"] = ollama_list.get("models", [])
            except Exception as e:
                logger.error(f"Failed to list Ollama models: {str(e)}")
        
        # Get local metadata models
        metadata_dir = os.path.join(self.models_dir, "metadata")
        if os.path.exists(metadata_dir):
            try:
                for filename in os.listdir(metadata_dir):
                    if filename.endswith(".json"):
                        file_path = os.path.join(metadata_dir, filename)
                        with open(file_path, 'r') as f:
                            model_info = json.load(f)
                            result["local_models"].append(model_info)
            except Exception as e:
                logger.error(f"Failed to list local models: {str(e)}")
        
        return result
    
    def direct_query(self, query: str, model_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Send a direct query to the model without using the structured analysis format.
        
        Args:
            query: The query to send to the model
            model_name: Optional model name to use (defaults to current model)
            
        Returns:
            Complete response from the model
        """
        model_to_use = model_name or self.model_name
        
        try:
            logger.info(f"Sending direct query to model {model_to_use}")
            response = ollama.chat(
                model=model_to_use,
                messages=[
                    {"role": "user", "content": query}
                ],
                options={"temperature": self.temperature}
            )
            
            logger.info(f"Received response from model")
            return response
            
        except Exception as e:
            logger.error(f"Failed to get response: {str(e)}")
            raise
    
    def generate_structured_analysis(self, 
                                    concept: str, 
                                    aspects: List[str], 
                                    parallel: bool = True,
                                    max_retries: int = 3,
                                    retry_delay: int = 2,
                                    use_direct_prompt: bool = True) -> Dict[str, str]:
        """
        Generate structured analysis for different aspects of a concept.
        
        Args:
            concept: The concept to analyze
            aspects: List of aspects to analyze
            parallel: Whether to run generations in parallel
            max_retries: Maximum number of retries on failure
            retry_delay: Delay between retries in seconds
            use_direct_prompt: Whether to use a direct, comprehensive prompt instead of per-aspect prompts
            
        Returns:
            Dictionary mapping aspects to their analyses
        """
        results = {}
        
        # If using a direct prompt, send a single comprehensive query
        if use_direct_prompt:
            try:
                prompt = self._create_comprehensive_prompt(concept, aspects)
                logger.info(f"Generating comprehensive analysis with direct prompt")
                
                response = ollama.chat(
                    model=self.model_name,
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    options={"temperature": self.temperature}
                )
                
                # Parse the response into separate aspect results
                full_content = response["message"]["content"]
                parsed_results = self._parse_comprehensive_response(full_content, aspects)
                
                # If parsing succeeded, return the parsed results
                if parsed_results and all(aspect in parsed_results for aspect in aspects):
                    logger.info(f"Successfully parsed comprehensive analysis")
                    return parsed_results
                
                # If parsing failed, fall back to per-aspect queries
                logger.warning(f"Failed to parse comprehensive response, falling back to per-aspect queries")
            except Exception as e:
                logger.error(f"Error in comprehensive analysis: {str(e)}")
                logger.warning(f"Falling back to per-aspect queries")
        
        # Process aspects in parallel or sequentially
        if parallel:
            # Generate analyses in parallel using ThreadPoolExecutor
            with ThreadPoolExecutor() as executor:
                # Map each aspect to a future
                future_to_aspect = {
                    executor.submit(self._generate_with_retry, concept, aspect, max_retries, retry_delay): aspect 
                    for aspect in aspects
                }
                
                # Collect results as they complete
                for future in future_to_aspect:
                    aspect = future_to_aspect[future]
                    try:
                        results[aspect] = future.result()
                    except Exception as e:
                        logger.error(f"Error in parallel generation for {aspect}: {str(e)}")
                        results[aspect] = f"Error generating analysis: {str(e)}"
        else:
            # Generate analyses sequentially
            for aspect in aspects:
                try:
                    results[aspect] = self._generate_with_retry(concept, aspect, max_retries, retry_delay)
                except Exception as e:
                    logger.error(f"Error generating analysis for {aspect}: {str(e)}")
                    results[aspect] = f"Error generating analysis: {str(e)}"
                
        return results
    
    def _create_comprehensive_prompt(self, concept: str, aspects: List[str]) -> str:
        """
        Create a prompt for comprehensive analysis of all aspects at once.
        
        Args:
            concept: The concept to analyze
            aspects: List of aspects to analyze
            
        Returns:
            Comprehensive prompt string
        """
        aspects_str = ", ".join(aspects)
        prompt = f"""Analyze the following concept from these aspects: {aspects_str}

        Concept: {concept}

        Format your response with clearly labeled sections for each aspect.
        For each aspect, provide 3-5 concise bullet points.
        Use • for bullet points.
        Do not add any explanations or extra text outside the bullet points.
        """
        return prompt
    
    def _parse_comprehensive_response(self, response: str, aspects: List[str]) -> Dict[str, str]:
        """
        Parse a comprehensive response into separate aspect results.
        
        Args:
            response: The full response text
            aspects: List of aspects to extract
            
        Returns:
            Dictionary mapping aspects to their analyses
        """
        results = {}
        
        # Look for headers or section markers
        current_aspect = None
        aspect_content = []
        
        # Convert response to lowercase for case-insensitive matching
        response_lines = response.strip().split('\n')
        
        for line in response_lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this line is a header for one of our aspects
            is_header = False
            for aspect in aspects:
                # Look for headers like "RISKS:", "Risks", "RISKS", etc.
                if aspect.lower() in line.lower() and (line.lower().endswith(':') or line.lower().startswith(aspect.lower())):
                    # Found a new section
                    if current_aspect:
                        # Save the previous section
                        results[current_aspect] = '\n'.join(aspect_content).strip()
                        aspect_content = []
                    
                    current_aspect = aspect
                    is_header = True
                    break
            
            if not is_header and current_aspect:
                # This line belongs to the current aspect
                aspect_content.append(line)
        
        # Don't forget the last section
        if current_aspect and aspect_content:
            results[current_aspect] = '\n'.join(aspect_content).strip()
        
        # If parsing failed, try a different approach using bullet points
        if not results:
            try:
                # Split by bullet points
                bullet_sections = response.split('•')
                
                # Group bullet points by aspect
                current_section = None
                for bullet in bullet_sections:
                    bullet = bullet.strip()
                    if not bullet:
                        continue
                        
                    # Try to identify which aspect this belongs to
                    for aspect in aspects:
                        if aspect.lower() in bullet.lower()[:30]:  # Check first 30 chars for aspect name
                            current_section = aspect
                            break
                            
                    if current_section and current_section in aspects:
                        if current_section not in results:
                            results[current_section] = ""
                        results[current_section] += f"• {bullet}\n"
            except Exception as e:
                logger.error(f"Error in bullet point parsing: {str(e)}")
        
        return results
    
    def _generate_with_retry(self, concept: str, aspect: str, max_retries: int, retry_delay: int) -> str:
        """
        Generate analysis for an aspect with retry logic.
        
        Args:
            concept: The concept to analyze
            aspect: The aspect to analyze
            max_retries: Maximum number of retries
            retry_delay: Delay between retries in seconds
            
        Returns:
            Generated analysis text
            
        Raises:
            Exception: If all retries fail
        """
        retry_count = 0
        last_error = None
        
        while retry_count < max_retries:
            try:
                prompt = self._create_prompt_for_aspect(concept, aspect)
                logger.info(f"Generating analysis for aspect: {aspect}")
                
                response = ollama.chat(
                    model=self.model_name,
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    options={"temperature": self.temperature}
                )
                
                analysis = response["message"]["content"]
                logger.info(f"Successfully generated analysis for {aspect}")
                return analysis
                
            except Exception as e:
                retry_count += 1
                last_error = e
                logger.warning(f"Attempt {retry_count}/{max_retries} failed for {aspect}: {str(e)}")
                if retry_count < max_retries:
                    time.sleep(retry_delay)
        
        # If we get here, all retries failed
        logger.error(f"All {max_retries} attempts failed for {aspect}: {str(last_error)}")
        raise Exception(f"Failed to generate analysis after {max_retries} attempts: {str(last_error)}")
    
    def _create_prompt_for_aspect(self, concept: str, aspect: str) -> str:
        """
        Create a specific prompt for analyzing an aspect of the concept.
        
        Args:
            concept: The concept to analyze
            aspect: The aspect to analyze
            
        Returns:
            Formatted prompt string
        """
        # Mapping of aspects to their specialized prompts
        prompts = {
            "executive_summary": f"""Provide a concise executive summary (3-5 bullet points) of this concept:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First key point highlighting the concept's core purpose and value proposition
            • Second point addressing the primary business opportunity or problem solved
            • Third point outlining the most important strategic considerations
            
            Make each point specific, actionable, and data-driven where possible. Do not add any headers, titles, or additional text.""",
            
            "risks": f"""Convert this concept into 3-5 clear bullet points about potential risks, challenges, and security concerns:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First critical risk with potential impacts and likelihood assessment
            • Second critical risk with potential impacts and likelihood assessment
            • Third critical risk with potential impacts and likelihood assessment
            
            Prioritize risks by severity. Include both technical and business risks. Be specific about potential impacts.
            Do not add any headers, titles, or additional text.""",
            
            "use_cases": f"""Convert this concept into 3-5 clear bullet points about primary use cases and applications:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First primary use case with specific user persona and business value
            • Second primary use case with specific user persona and business value
            • Third primary use case with specific user persona and business value
            
            Focus on high-value, realistic scenarios. Prioritize by business impact. Include target users for each case.
            Do not add any headers, titles, or additional text.""",
            
            "recommendations": f"""Convert this concept into 3-5 clear bullet points with key implementation recommendations:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First critical recommendation with specific action items and expected outcomes
            • Second critical recommendation with specific action items and expected outcomes
            • Third critical recommendation with specific action items and expected outcomes
            
            Make recommendations specific, actionable, and prioritized. Include expected outcomes for each.
            Do not add any headers, titles, or additional text.""",
            
            "stakeholders": f"""Convert this concept into 3-5 clear bullet points about key stakeholders and their interests:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First key stakeholder group with their specific interests, concerns, and level of influence
            • Second key stakeholder group with their specific interests, concerns, and level of influence
            • Third key stakeholder group with their specific interests, concerns, and level of influence
            
            Include both internal and external stakeholders. Specify their level of influence and key concerns.
            Do not add any headers, titles, or additional text.""",
            
            "implementation_timeline": f"""Convert this concept into 3-5 clear bullet points outlining an implementation timeline:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • Phase 1 (Timeframe): Specific milestones and deliverables with estimated completion times
            • Phase 2 (Timeframe): Specific milestones and deliverables with estimated completion times
            • Phase 3 (Timeframe): Specific milestones and deliverables with estimated completion times
            
            Include realistic timeframes for each phase. Specify dependencies between phases where relevant.
            Do not add any headers, titles, or additional text.""",
            
            "cost_considerations": f"""Convert this concept into 3-5 clear bullet points about cost considerations and ROI analysis:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • Initial investment required with breakdown of major cost categories and estimated amounts
            • Ongoing operational costs with specific figures or percentages
            • Expected ROI timeline with key financial metrics and payback period
            
            Be specific about costs where possible. Include both capital and operational expenses.
            Do not add any headers, titles, or additional text.""",
            
            "success_metrics": f"""Convert this concept into 3-5 clear bullet points about key performance indicators and success metrics:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First critical KPI with specific measurement method, target value, and tracking frequency
            • Second critical KPI with specific measurement method, target value, and tracking frequency
            • Third critical KPI with specific measurement method, target value, and tracking frequency
            
            Include both quantitative and qualitative metrics. Specify how each will be measured and tracked.
            Do not add any headers, titles, or additional text.""",
            
            "regulatory_compliance": f"""Convert this concept into 3-5 clear bullet points about regulatory and compliance considerations:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First key regulation or compliance requirement with specific impact and mitigation approach
            • Second key regulation or compliance requirement with specific impact and mitigation approach
            • Third key regulation or compliance requirement with specific impact and mitigation approach
            
            Focus on regulations with direct impact on implementation. Include industry-specific requirements.
            Do not add any headers, titles, or additional text.""",
            
            "technical_requirements": f"""Convert this concept into 3-5 clear bullet points about technical requirements and infrastructure needs:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First critical technical requirement with specific capabilities, components, and integration points
            • Second critical technical requirement with specific capabilities, components, and integration points
            • Third critical technical requirement with specific capabilities, components, and integration points
            
            Include hardware, software, and connectivity requirements. Specify capacity and performance needs.
            Do not add any headers, titles, or additional text.""",
            
            "market_analysis": f"""Convert this concept into 3-5 clear bullet points about market analysis and competitive landscape:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • Market size and growth projections with specific figures and trends
            • Key competitors with their strengths, weaknesses, and market positions
            • Market differentiators and unique value proposition compared to alternatives
            
            Include current market trends and competitive landscape. Cite specific market segments.
            Do not add any headers, titles, or additional text.""",
            
            "next_steps": f"""Convert this concept into 3-5 clear bullet points about prioritized next steps:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First immediate action item with specific owner, deadline, and expected outcome
            • Second immediate action item with specific owner, deadline, and expected outcome
            • Third immediate action item with specific owner, deadline, and expected outcome
            
            Prioritize steps by urgency and impact. Include specific timeframes and responsible parties where applicable.
            Do not add any headers, titles, or additional text.""",
            
            "business_objectives": f"""Convert this concept into 3-5 clear bullet points outlining key business objectives:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First key business objective with specific measurable outcomes and strategic importance
            • Second key business objective with specific measurable outcomes and strategic importance
            • Third key business objective with specific measurable outcomes and strategic importance
            
            Focus on SMART objectives (Specific, Measurable, Achievable, Relevant, Time-bound).
            Include business value and strategic alignment for each objective.
            Do not add any headers, titles, or additional text.""",
            
            "functional_requirements": f"""Convert this concept into 4-6 clear bullet points outlining functional requirements:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First functional requirement with specific capabilities and acceptance criteria
            • Second functional requirement with specific capabilities and acceptance criteria
            • Third functional requirement with specific capabilities and acceptance criteria
            
            Focus on what the system must do rather than how. Describe features and capabilities from a user perspective.
            Make each requirement testable. Include priority level (Critical/High/Medium/Low) for each.
            Do not add any headers, titles, or additional text.""",
            
            "business_requirements": f"""Convert this concept into 4-6 clear bullet points outlining business requirements:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • First business requirement with specific business value and relation to functional requirements
            • Second business requirement with specific business value and relation to functional requirements
            • Third business requirement with specific business value and relation to functional requirements
            
            Focus on business needs rather than technical implementation. Specify business processes affected.
            Include relationship with functional requirements (e.g., "Enables FR-1, FR-3").
            Do not add any headers, titles, or additional text.""",
            
            "requirements_relationships": f"""Analyze this concept and provide 4-6 clear bullet points mapping relationships between functional and business requirements:
            
            {concept}
            
            Format exactly like this, using bullet points (•):
            
            • Business Requirement 1 → Functional Requirements A, B: Brief explanation of how functional requirements support this business need
            • Business Requirement 2 → Functional Requirements C, D, E: Brief explanation of how functional requirements support this business need
            • Business Requirement 3 → Functional Requirements F: Brief explanation of how functional requirements support this business need
            
            Focus on clear traceability between business needs and system capabilities.
            Highlight dependencies and priorities. Include any potential conflicts or trade-offs.
            Do not add any headers, titles, or additional text."""
        }
        
        return prompts.get(aspect, f"What are the implications for {aspect} in this concept: {concept}")

    def generate_use_case_diagram_data(self, concept: str, analysis_results: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """
        Generate data for a UML use case diagram based on the concept and analysis results.
        
        Args:
            concept: The business concept
            analysis_results: Previously generated analysis results
            
        Returns:
            Dictionary containing actors, use cases and relationships for diagram generation,
            or None if generation failed
        """
        try:
            # Combine relevant sections from analysis for context
            relevant_sections = []
            
            # Order of priority for relevant sections
            sections_to_include = [
                "use_cases", 
                "functional_requirements", 
                "stakeholders", 
                "business_requirements",
                "executive_summary"
            ]
            
            for section in sections_to_include:
                if section in analysis_results and analysis_results[section]:
                    relevant_sections.append(f"{section.upper()}:\n{analysis_results[section]}")
            
            context = "\n\n".join(relevant_sections)
            
            # If we don't have enough context, use the concept itself
            if len(context.split()) < 50:
                context = concept
                
            # Create prompt for use case diagram data extraction
            prompt = f"""Analyze this business concept and extract use case diagram information in JSON format:
            
            CONCEPT: {concept}
            
            ANALYSIS CONTEXT:
            {context}
            
            Generate a complete use case diagram specification with all actors (both human and system actors), 
            all use cases extracted from the requirements, and relationships between actors and use cases.
            
            Return ONLY a valid JSON object with no explanations before or after, exactly in this format:
            {{
                "actors": ["Actor1", "Actor2"],
                "use_cases": ["Use Case 1", "Use Case 2"],
                "relationships": [
                    {{"actor": "Actor1", "use_cases": ["Use Case 1", "Use Case 2"]}},
                    {{"actor": "Actor2", "use_cases": ["Use Case 2"]}}
                ]
            }}
            
            Ensure all use cases are specific, action-oriented capabilities from the user's perspective.
            Include ALL relevant actors (users, admin, external systems) and ALL meaningful use cases.
            """
            
            logger.info("Generating use case diagram data from analysis")
            
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                options={"temperature": self.temperature}
            )
            
            content = response["message"]["content"]
            
            # Try to extract JSON from the response if it's not pure JSON
            try:
                import json
                if not content.strip().startswith('{'):
                    import re
                    json_match = re.search(r'({[\s\S]*})', content)
                    if json_match:
                        content = json_match.group(1)
                
                # Parse the JSON
                use_case_data = json.loads(content)
                
                # Basic validation
                if not isinstance(use_case_data, dict):
                    raise ValueError("Response is not a dictionary")
                    
                required_keys = ["actors", "use_cases", "relationships"]
                for key in required_keys:
                    if key not in use_case_data:
                        raise ValueError(f"Missing required key: {key}")
                
                logger.info("Successfully generated use case diagram data")
                return use_case_data
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.debug(f"Problematic content: {content}")
                return None
            except ValueError as e:
                logger.error(f"Invalid use case data structure: {e}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to generate use case diagram data: {str(e)}")
            return None
    
    def save_results_to_file(self, results: Dict[str, str], filename: str, ensure_dir: bool = True) -> None:
        """
        Save analysis results to a JSON file.
        
        Args:
            results: Dictionary of analysis results
            filename: Path to save the file
            ensure_dir: Whether to create directories if they don't exist
            
        Raises:
            Exception: If saving fails
        """
        try:
            # Create directory if it doesn't exist and ensure_dir is True
            if ensure_dir:
                directory = os.path.dirname(filename)
                if directory and not os.path.exists(directory):
                    os.makedirs(directory)
            
            with open(filename, 'w') as file:
                json.dump(results, file, indent=4)
            logger.info(f"Results saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving results to file: {str(e)}")
            raise
    
    def batch_analyze_concepts(self, concepts: List[Dict[str, Any]], output_dir: str = "results") -> List[Dict[str, Any]]:
        """
        Analyze multiple concepts in batch mode.
        
        Args:
            concepts: List of concept dictionaries, each with 'name', 'description', and 'aspects' keys
            output_dir: Directory to save individual results
            
        Returns:
            List of results dictionaries, each with 'name', 'results', and 'filename' keys
        """
        os.makedirs(output_dir, exist_ok=True)
        all_results = []
        
        for i, concept_data in enumerate(concepts):
            concept_name = concept_data.get('name', f"concept_{i+1}")
            concept_desc = concept_data.get('description', "")
            aspects = concept_data.get('aspects', ["executive_summary", "risks", "use_cases", "recommendations", 
                                    "stakeholders", "market_analysis", "next_steps"])
            
            logger.info(f"Analyzing concept: {concept_name} ({i+1}/{len(concepts)})")
            
            try:
                results = self.generate_structured_analysis(concept_desc, aspects)
                filename = os.path.join(output_dir, f"{concept_name.lower().replace(' ', '_')}_analysis.json")
                
                self.save_results_to_file(results, filename)
                
                all_results.append({
                    'name': concept_name,
                    'results': results,
                    'filename': filename
                })
                
            except Exception as e:
                logger.error(f"Failed to analyze concept {concept_name}: {str(e)}")
                all_results.append({
                    'name': concept_name,
                    'error': str(e)
                })
        
        return all_results

    def generate_aws_architecture_diagram(self, concept_name: str, analysis_results: Dict[str, str]) -> Optional[str]:
        """
        Generate an AWS architecture diagram based on the analysis results.
        Installs required dependencies if needed.
        
        Args:
            concept_name: Name of the concept
            analysis_results: Analysis results from generate_structured_analysis
            
        Returns:
            Path to generated diagram file, or None if generation failed
        """
        try: 
            from diagram_generation import AWSArchitectureDiagramGenerator
            
            # Generate the diagram
            generator = AWSArchitectureDiagramGenerator()
            diagram_path = generator.generate_diagram_for_analysis_results(
                concept_name,
                analysis_results
            )
            
            logger.info(f"AWS architecture diagram generated successfully at: {diagram_path}")
            return diagram_path
        except Exception as e:
            logger.error(f"Failed to generate AWS architecture diagram: {str(e)}")
            return None


def main():
    # Initialize the tuner with a specific temperature and models directory
    tuner = LlamaFineTuner(temperature=0.5, models_dir="models")
    
    # Create a specialized model with description and tags - force recreation
    try:
        model_info = tuner.create_specialized_model(
            "structured-analysis-assistant",
            description="Specialized model for structured concept analysis with AWS requirements support",
            tags=["analysis", "structured", "bullet-points", "aws"],
            force_recreate=True  # Force recreation to apply new system prompt
        )
        logger.info(f"Specialized model created successfully: {model_info['name']}")
        
        # Export the model to a custom directory
        export_path = tuner.export_model()
        logger.info(f"Model exported to: {export_path}")
    except Exception as e:
        logger.error(f"Could not create or export specialized model: {e}")
        logger.info("Continuing with the base model...")
    
    # Example online clothing business concept
    concept_name = "Online Clothing Business"
    clothing_concept = """
    An online clothing business selling trendy fashion items through e-commerce platforms.
    The business will source products from manufacturers, maintain inventory, and ship directly to customers.
    It will include features like an online store, payment processing, order management, and marketing strategies.
    """
    
    # Test the model with a direct query to validate structured output
    try:
        logger.info("Testing model with direct query...")
        
        # Send a direct query that should trigger the structured format
        test_response = tuner.direct_query(
            "I want to start an online clothing business. Can you help me make a business for this?",
        )
        
        # Print the full response for debugging
        print("\nDIRECT QUERY TEST RESPONSE:")
        print(test_response["message"]["content"])
        
    except Exception as e:
        logger.error(f"Test query failed: {e}")
    
    # Generate structured analysis using the comprehensive approach
    aspects = [
        "executive_summary", "business_objectives", 
        "functional_requirements", "business_requirements", "requirements_relationships",
        "risks", "use_cases", "recommendations", 
        "stakeholders", "market_analysis", "next_steps"
    ]

    results = tuner.generate_structured_analysis(
        clothing_concept, 
        aspects, 
        parallel=True,
        use_direct_prompt=True  # Use the comprehensive prompt approach
    )
    
    # Display results
    print("\nSTRUCTURED ANALYSIS RESULTS:")
    for aspect, content in results.items():
        print(f"\n{aspect.upper()}:")
        print(content)

    # Generate use case diagram data
    use_case_data = tuner.generate_use_case_diagram_data(clothing_concept, results)
    if use_case_data:
        print("\nUSE CASE DIAGRAM DATA GENERATED:")
        import json
        print(json.dumps(use_case_data, indent=2))
        
        # Add use case data to results
        results["use_case_diagram_data"] = use_case_data
    else:
        print("\nFailed to generate use case diagram data. Check logs for details.")
    
    # Save results to a timestamped file
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    results_file = f"results/clothing_business_analysis_{timestamp}.json"  # Define results_file variable here
    tuner.save_results_to_file(results, f"results/clothing_business_analysis_{timestamp}.json")

    # Generate and save AWS architecture diagram
    diagram_path = tuner.generate_aws_architecture_diagram(concept_name, results)
    if diagram_path:
        print(f"\nAWS ARCHITECTURE DIAGRAM GENERATED: {diagram_path}")
        
        # Add diagram path to results
        results["aws_architecture_diagram"] = diagram_path
        tuner.save_results_to_file(results, results_file)  # Update the saved results with diagram path
        
        # Try to display the diagram if running in a GUI environment
        try:
            import platform
            if platform.system() == "Darwin":  # macOS
                subprocess.run(["open", diagram_path], check=False)
            elif platform.system() == "Windows":
                subprocess.run(["start", diagram_path], shell=True, check=False)
            elif platform.system() == "Linux":
                subprocess.run(["xdg-open", diagram_path], check=False)
        except Exception as e:
            logger.info(f"Could not open diagram automatically: {e}")
            
        print(f"Architecture diagram shows how AWS services satisfy system requirements specified in analysis.")
    else:
        print("\nFailed to generate AWS architecture diagram. Please check logs for details.")


if __name__ == "__main__":
    main()
