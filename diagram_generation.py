import os
from typing import List, Dict, Any, Optional, Tuple
import logging
from diagrams import Diagram, Cluster
from diagrams.aws.compute import Lambda
from diagrams.aws.database import Dynamodb
from diagrams.aws.storage import S3
from diagrams.aws.integration import Eventbridge
from diagrams.aws.ml import Rekognition, Comprehend, SagemakerModel
from diagrams.aws.network import APIGateway
from diagrams.aws.security import Cognito
from diagrams.aws.analytics import Athena, Glue
from diagrams.aws.general import Users

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AWSArchitectureDiagramGenerator:
    """
    Class for generating AWS architecture diagrams based on business concept analysis.
    """
    
    def __init__(self, diagrams_dir: str = "diagrams"):
        """
        Initialize the AWSArchitectureDiagramGenerator.
        
        Args:
            diagrams_dir: Directory to store generated diagrams
        """
        self.diagrams_dir = diagrams_dir
        os.makedirs(self.diagrams_dir, exist_ok=True)
        logger.info(f"Initialized AWSArchitectureDiagramGenerator, diagrams will be saved to {os.path.abspath(diagrams_dir)}")
    
    def generate_basic_architecture(self, 
                                   concept_name: str, 
                                   description: str = "",
                                   include_ml: bool = True,
                                   req_to_services: Dict[str, List[str]] = None) -> str:
        """
        Generate a basic AWS architecture diagram suitable for most business concepts.
        
        Args:
            concept_name: Name of the business concept
            description: Brief description of the concept
            include_ml: Whether to include ML services in the diagram
            
        Returns:
            Path to the generated diagram file
        """
        # Sanitize concept name for filename
        filename = concept_name.lower().replace(' ', '_').replace('-', '_')
        output_path = os.path.join(self.diagrams_dir, f"{filename}_aws_architecture")
        
        logger.info(f"Generating basic AWS architecture diagram for: {concept_name}")
        
        # Create the diagram
        with Diagram(
            name=f"{concept_name} - AWS Architecture",
            filename=output_path,
            show=False,
            direction="TB"  # Top to Bottom
        ) as diag:
            # Users
            users = Users("Customers/Users")
            
            # Authentication
            with Cluster("Authentication"):
                cognito = Cognito("Amazon Cognito")
            
            # API layer
            with Cluster("API Layer"):
                api = APIGateway("API Gateway")
                event_bridge = Eventbridge("EventBridge")
            
            # Compute layer
            with Cluster("Processing Layer"):
                api_handler = Lambda("API Handler")
                process_data = Lambda("Process Data")
                business_logic = Lambda("Business Logic")
            
            # Storage layer
            with Cluster("Storage Layer"):
                dynamodb = Dynamodb("DynamoDB")
                s3 = S3("S3 Storage")
            
            # ML/Analytics layer (optional)
            if include_ml:
                with Cluster("ML & Analytics"):
                    comprehend = Comprehend("Amazon Comprehend")
                    model = SagemakerModel("SageMaker")
                    glue = Glue("AWS Glue")
                    athena = Athena("Amazon Athena")
            
            # Define the connections
            users >> api
            api >> cognito
            api >> api_handler
            api_handler >> business_logic
            business_logic >> dynamodb
            business_logic >> s3
            business_logic >> process_data
            event_bridge >> process_data
            
            # ML connections if included
            if include_ml:
                process_data >> comprehend
                process_data >> model
                s3 >> glue
                glue >> athena

            # Add requirements mapping as a legend
            if req_to_services:
                # Create a separate diagram file with requirements mapping
                self._create_requirements_legend(concept_name, req_to_services)
                
                # Add note in diagram about requirements satisfaction
                diag.dot.attr(label=f"\n\nNote: See requirements-mapping-{filename}.txt for details on how AWS services satisfy system requirements")
        
        logger.info(f"Generated AWS architecture diagram at: {output_path}.png")
        return f"{output_path}.png"
    
    def _create_requirements_legend(self, concept_name: str, req_to_services: Dict[str, List[str]]) -> str:
        """
        Create a text file mapping requirements to AWS services.
        
        Args:
            concept_name: Name of the business concept
            req_to_services: Mapping from requirement IDs to AWS services
            
        Returns:
            Path to the generated text file
        """
        # Sanitize concept name for filename
        filename = concept_name.lower().replace(' ', '_').replace('-', '_')
        output_path = os.path.join(self.diagrams_dir, f"requirements-mapping-{filename}.txt")
        
        # Create the mapping file
        with open(output_path, 'w') as f:
            f.write(f"# Requirements Mapping for {concept_name}\n\n")
            f.write("This document shows how AWS services satisfy system requirements.\n\n")
            
            # Add requirement to services mapping
            f.write("## Requirement to AWS Service Mapping\n\n")
            for req_id, services in req_to_services.items():
                if services:
                    f.write(f"- {req_id}: {', '.join(services)}\n")
            
            # Add AWS service to requirements mapping
            f.write("\n## AWS Service to Requirements Mapping\n\n")
            service_to_reqs = {}
            for req_id, services in req_to_services.items():
                for service in services:
                    if service not in service_to_reqs:
                        service_to_reqs[service] = []
                    service_to_reqs[service].append(req_id)
            
            for service, reqs in sorted(service_to_reqs.items()):
                f.write(f"- {service}: {', '.join(reqs)}\n")
        
        logger.info(f"Generated requirements mapping at: {output_path}")
        return output_path
    
    def generate_ecommerce_architecture(self, concept_name: str, req_to_services: Dict[str, List[str]] = None) -> str:
        """
        Generate an AWS architecture diagram specialized for e-commerce applications.
        
        Args:
            concept_name: Name of the e-commerce business concept
            req_to_services: Optional mapping from requirement IDs to AWS services
            
        Returns:
            Path to the generated diagram file
        """
        from diagrams.aws.compute import ElasticBeanstalk
        from diagrams.aws.database import RDS, ElastiCache
        from diagrams.aws.network import CloudFront, ELB
        from diagrams.aws.integration import SQS
        from diagrams.aws.engagement import SES
        
        # Sanitize concept name for filename
        filename = concept_name.lower().replace(' ', '_').replace('-', '_')
        output_path = os.path.join(self.diagrams_dir, f"{filename}_ecommerce_aws_architecture")
        
        logger.info(f"Generating e-commerce AWS architecture for: {concept_name}")
        
        # Create the diagram
        with Diagram(
            name=f"{concept_name} - E-commerce AWS Architecture",
            filename=output_path,
            show=False
        ) as diag:
            # Users
            users = Users("Customers")
            
            # Content delivery and load balancing
            with Cluster("Content Delivery"):
                cdn = CloudFront("CloudFront")
                lb = ELB("Load Balancer")
            
            # Authentication
            with Cluster("Authentication"):
                cognito = Cognito("Amazon Cognito")
            
            # Web application
            with Cluster("Web Application"):
                webapp = ElasticBeanstalk("E-commerce App")
            
            # APIs
            with Cluster("API Layer"):
                api = APIGateway("API Gateway")
                payment_api = Lambda("Payment Processing")
                inventory_api = Lambda("Inventory Management")
                order_api = Lambda("Order Processing")
            
            # Databases
            with Cluster("Database Layer"):
                product_db = RDS("Product Database")
                user_db = RDS("User Database")
                order_db = RDS("Order Database")
                cache = ElastiCache("Session Cache")
            
            # Background processing
            with Cluster("Background Processing"):
                queue = SQS("Order Queue")
                processor = Lambda("Order Processor")
                email = SES("Email Notifications")
            
            # Storage
            with Cluster("Storage"):
                assets = S3("Product Images")
                backups = S3("Backups")
            
            # Analytics
            with Cluster("Analytics"):
                events = Eventbridge("Event Bus")
                analytics = Lambda("Analytics Processor")
                data_lake = S3("Data Lake")
                reporting = Athena("Reporting")
            
            # Define the connections - User flow
            users >> cdn >> lb >> webapp
            webapp >> cognito
            webapp >> api
            
            # API connections
            api >> payment_api
            api >> inventory_api
            api >> order_api
            
            # Database connections
            payment_api >> user_db
            inventory_api >> product_db
            order_api >> order_db
            webapp >> cache
            
            # Order processing flow
            order_api >> queue >> processor
            processor >> email
            
            # Storage connections
            webapp >> assets
            
            # Analytics flow
            webapp >> events >> analytics >> data_lake
            data_lake >> reporting

            # Add requirements mapping as a legend
            if req_to_services:
                # Create a separate diagram file with requirements mapping
                self._create_requirements_legend(concept_name, req_to_services)
                
                # Add note in diagram about requirements satisfaction
                # (This is a limitation of the diagrams library - can't add text directly,
                # but we'll note the mapping in the diagram title)
                diag.dot.attr(label=f"\n\nNote: See requirements-mapping-{filename}.txt for details on how AWS services satisfy system requirements")
        
        logger.info(f"Generated e-commerce AWS architecture at: {output_path}.png")
        return f"{output_path}.png"
    
    def generate_diagram_from_requirements(self,
                                         concept_name: str,
                                         functional_requirements: List[str],
                                         business_requirements: List[str]) -> str:
        """
        Generate an AWS architecture diagram based on functional and business requirements.
        
        Args:
            concept_name: Name of the business concept
            functional_requirements: List of functional requirements as bullet points
            business_requirements: List of business requirements as bullet points
            
        Returns:
            Path to the generated diagram file
        """
        # Determine the diagram type based on requirements analysis
        is_ecommerce = False
        needs_ml = False
        needs_realtime = False
        
        # Simple requirement analysis
        combined_reqs = ' '.join(functional_requirements + business_requirements).lower()
        
        if any(term in combined_reqs for term in ['ecommerce', 'e-commerce', 'shop', 'store', 'product', 'inventory']):
            is_ecommerce = True
        
        if any(term in combined_reqs for term in ['ml', 'machine learning', 'ai', 'predict', 'analyze', 'insight']):
            needs_ml = True
            
        if any(term in combined_reqs for term in ['realtime', 'real-time', 'streaming', 'immediate']):
            needs_realtime = True

        # Create mapping of requirements to AWS services that satisfy them
        req_to_services = self._map_requirements_to_services(functional_requirements, business_requirements)
            
        # Generate appropriate diagram
        if is_ecommerce:
            return self.generate_ecommerce_architecture(concept_name, req_to_services)
        else:
            return self.generate_basic_architecture(concept_name, include_ml=needs_ml, req_to_services=req_to_services)

    def _map_requirements_to_services(self, functional_requirements: List[str], business_requirements: List[str]) -> Dict[str, List[str]]:
        """
        Map requirements to AWS services that satisfy them.
        
        Args:
            functional_requirements: List of functional requirements
            business_requirements: List of business requirements
            
        Returns:
            Dictionary mapping requirement ID to list of AWS services
        """
        req_to_services = {}
        
        # Process functional requirements
        for i, req in enumerate(functional_requirements):
            req_id = f"FR{i+1}"
            req_lower = req.lower()
            services = []
            
            # User authentication and authorization
            if any(term in req_lower for term in ['auth', 'login', 'user', 'permission']):
                services.extend(['Amazon Cognito', 'IAM'])
                
            # Data storage
            if any(term in req_lower for term in ['data', 'store', 'database', 'persist']):
                if 'relation' in req_lower:
                    services.append('RDS')
                else:
                    services.append('DynamoDB')
                if 'file' in req_lower or 'image' in req_lower or 'document' in req_lower:
                    services.append('S3')
                    
            # API and processing
            if any(term in req_lower for term in ['api', 'endpoint', 'request', 'response']):
                services.append('API Gateway')
            if 'process' in req_lower or 'function' in req_lower:
                services.append('Lambda')
                
            # Analytics and ML
            if any(term in req_lower for term in ['analytic', 'report', 'insight']):
                services.extend(['Athena', 'QuickSight'])
            if any(term in req_lower for term in ['ml', 'ai', 'predict', 'recommend']):
                services.extend(['SageMaker', 'Comprehend'])
                
            req_to_services[req_id] = services
        
        # Process business requirements  
        for i, req in enumerate(business_requirements):
            req_id = f"BR{i+1}"
            req_lower = req.lower()
            services = []
            
            # Scalability and reliability
            if any(term in req_lower for term in ['scale', 'grow', 'traffic']):
                services.extend(['Auto Scaling', 'ELB'])
            if any(term in req_lower for term in ['reliable', 'availability', 'uptime']):
                services.extend(['Multi-AZ', 'Route 53'])
                
            # Security and compliance
            if any(term in req_lower for term in ['secure', 'compliance', 'protect']):
                services.extend(['WAF', 'Shield', 'VPC'])
                
            # Cost optimization
            if any(term in req_lower for term in ['cost', 'budget', 'expense']):
                services.extend(['Lambda', 'DynamoDB', 'Serverless'])
                
            req_to_services[req_id] = services
        
        return req_to_services

    def generate_diagram_for_analysis_results(self, 
                                            concept_name: str,
                                            analysis_results: Dict[str, str]) -> str:
        """
        Generate an AWS architecture diagram based on analysis results from LlamaFineTuner.
        
        Args:
            concept_name: Name of the business concept
            analysis_results: Dictionary of analysis results with different aspects
            
        Returns:
            Path to the generated diagram file
        """
        # Extract functional and business requirements if available
        functional_requirements = []
        business_requirements = []
        
        if 'functional_requirements' in analysis_results:
            # Extract bullet points from the text
            for line in analysis_results['functional_requirements'].split('\n'):
                if line.strip().startswith('•'):
                    functional_requirements.append(line.strip())
        
        if 'business_requirements' in analysis_results:
            # Extract bullet points from the text
            for line in analysis_results['business_requirements'].split('\n'):
                if line.strip().startswith('•'):
                    business_requirements.append(line.strip())
        
        # If we have requirements, generate based on them
        if functional_requirements or business_requirements:
            return self.generate_diagram_from_requirements(
                concept_name, 
                functional_requirements, 
                business_requirements
            )
        
        # Otherwise, make a more general analysis of the full content
        is_ecommerce = False
        needs_ml = False
        
        # Check all analysis sections for relevant keywords
        for aspect, content in analysis_results.items():
            content_lower = content.lower()
            
            if any(term in content_lower for term in ['ecommerce', 'e-commerce', 'shop', 'store', 'product', 'inventory']):
                is_ecommerce = True
                
            if any(term in content_lower for term in ['ml', 'machine learning', 'ai', 'predict', 'analyze', 'insight']):
                needs_ml = True

        # Create a basic mapping from content analysis if we don't have specific requirements
        if not functional_requirements and not business_requirements:
            # Create some placeholder requirements based on the content
            generic_reqs = self._extract_generic_requirements(analysis_results)
            req_to_services = self._map_requirements_to_services(
                generic_reqs.get('functional', []), 
                generic_reqs.get('business', [])
            )
        else:
            req_to_services = None
        
        # Generate appropriate diagram
        if is_ecommerce:
            return self.generate_ecommerce_architecture(concept_name)
        else:
            return self.generate_basic_architecture(concept_name, include_ml=needs_ml)
        