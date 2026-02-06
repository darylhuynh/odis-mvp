"""Health Rule database model."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON, Float
from sqlalchemy.sql import func
from .base import Base


class HealthRuleModel(Base):
    """Health Rule database model for health intelligence."""
    __tablename__ = "health_rules"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    version = Column(String(20), default="1.0.0")
    description = Column(Text, nullable=False)
    
    # Rule configuration
    category = Column(String(50), nullable=False)  # CPU, MEMORY, INTERFACE, OPTICS, etc.
    metric_type = Column(String(50), nullable=False)  # utilization, errors, drops, temperature, etc.
    data_source = Column(String(50), nullable=False)  # telemetry, snmp, cli
    
    # Thresholds
    warning_threshold = Column(Float, nullable=True)
    critical_threshold = Column(Float, nullable=True)
    threshold_operator = Column(String(10), default=">=")  # >=, <=, ==, >, <
    threshold_unit = Column(String(20), nullable=True)  # %, count, Mbps, celsius, etc.
    
    # Evaluation settings
    evaluation_interval = Column(Integer, default=300)  # seconds
    evaluation_window = Column(Integer, default=300)  # seconds for rolling window
    aggregation_method = Column(String(20), default="avg")  # avg, max, min, sum, last
    
    # Conditions
    conditions = Column(JSON, default=[])  # Additional filter conditions
    cli_commands = Column(JSON, default=[])  # CLI commands to collect data
    oid_paths = Column(JSON, default=[])  # SNMP OID paths
    telemetry_paths = Column(JSON, default=[])  # Telemetry sensor paths
    
    # Product/component targeting
    product_ids = Column(JSON, default=[])
    component = Column(String(50), nullable=True)
    tags = Column(JSON, default=[])
    
    # Multi-tenancy
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False, index=True)
    
    # Metadata
    is_enabled = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
