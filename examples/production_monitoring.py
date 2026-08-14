"""
Production Monitoring Example
==============================

A comprehensive, production-ready example showing how to use HookedLLM for:
- Cost tracking and budgeting
- Error alerting
- Performance monitoring
- Structured logging
- Metrics aggregation

This example demonstrates patterns you'd use in a real production application.
"""

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

import hookedllm
from openai import AsyncOpenAI

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": %(message)s}',
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# =============================================================================
# Cost Tracking
# =============================================================================

@dataclass
class CostTracker:
    """Track LLM costs and enforce budgets."""
    
    # Pricing per 1M tokens (update these based on current pricing)
    PRICING = {
        "gpt-4": {"input": 30.0, "output": 60.0},
        "gpt-4-turbo": {"input": 10.0, "output": 30.0},
        "gpt-4o": {"input": 5.0, "output": 15.0},
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},
        "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
    }
    
    total_cost: float = 0.0
    calls: int = 0
    total_tokens: int = 0
    costs_by_model: Dict[str, float] = field(default_factory=dict)
    daily_budget: float = 100.0  # $100/day
    alert_threshold: float = 0.8  # Alert at 80% of budget
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost for a single call."""
        # Find matching pricing (handle versioned model names)
        base_model = model.split("-")[0:2]  # e.g., "gpt-4" from "gpt-4-0613"
        base_model_key = "-".join(base_model)
        
        pricing = self.PRICING.get(model) or self.PRICING.get(base_model_key)
        if not pricing:
            logger.warning(f"Unknown model pricing: {model}, using default")
            pricing = {"input": 5.0, "output": 15.0}
        
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        return input_cost + output_cost
    
    async def track_cost(self, call_input, call_output, context):
        """Hook to track costs after each call."""
        if not call_output.usage:
            return
        
        usage = call_output.usage
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)
        total_tokens = usage.get("total_tokens", input_tokens + output_tokens)
        
        cost = self.calculate_cost(
            call_input.model,
            input_tokens,
            output_tokens
        )
        
        self.total_cost += cost
        self.calls += 1
        self.total_tokens += total_tokens
        
        if call_input.model not in self.costs_by_model:
            self.costs_by_model[call_input.model] = 0.0
        self.costs_by_model[call_input.model] += cost
        
        # Check budget
        budget_used = (self.total_cost / self.daily_budget) * 100
        
        # Log structured data
        logger.info(
            json.dumps({
                "event": "llm_call_cost",
                "call_id": context.call_id,
                "model": call_input.model,
                "tokens": {
                    "input": input_tokens,
                    "output": output_tokens,
                    "total": total_tokens,
                },
                "cost_usd": round(cost, 6),
                "total_cost_usd": round(self.total_cost, 2),
                "budget_used_pct": round(budget_used, 2),
            })
        )
        
        # Alert if approaching budget
        if budget_used >= (self.alert_threshold * 100):
            logger.warning(
                json.dumps({
                    "event": "budget_alert",
                    "total_cost_usd": round(self.total_cost, 2),
                    "daily_budget_usd": self.daily_budget,
                    "budget_used_pct": round(budget_used, 2),
                    "calls": self.calls,
                })
            )
    
    def get_summary(self) -> Dict:
        """Get cost summary."""
        return {
            "total_cost_usd": round(self.total_cost, 2),
            "calls": self.calls,
            "total_tokens": self.total_tokens,
            "avg_cost_per_call": round(self.total_cost / max(self.calls, 1), 4),
            "costs_by_model": {
                model: round(cost, 2)
                for model, cost in self.costs_by_model.items()
            },
        }


# =============================================================================
# Error Alerting
# =============================================================================

@dataclass
class ErrorAlerter:
    """Alert on errors with exponential backoff."""
    
    error_count: int = 0
    recent_errors: List[Dict] = field(default_factory=list)
    max_recent_errors: int = 10
    
    async def handle_error(self, call_input, error, context):
        """Hook to handle errors."""
        self.error_count += 1
        
        error_info = {
            "timestamp": datetime.now().isoformat(),
            "call_id": context.call_id,
            "model": call_input.model,
            "error_type": type(error).__name__,
            "error_message": str(error),
        }
        
        self.recent_errors.append(error_info)
        if len(self.recent_errors) > self.max_recent_errors:
            self.recent_errors.pop(0)
        
        # Log error
        logger.error(
            json.dumps({
                "event": "llm_call_error",
                **error_info,
            })
        )
        
        # Alert logic (in production, send to Slack/PagerDuty/etc.)
        if self.error_count % 5 == 0:  # Alert every 5 errors
            logger.critical(
                json.dumps({
                    "event": "error_threshold_alert",
                    "error_count": self.error_count,
                    "recent_errors": self.recent_errors[-3:],  # Last 3 errors
                })
            )
    
    def get_summary(self) -> Dict:
        """Get error summary."""
        return {
            "total_errors": self.error_count,
            "recent_errors_count": len(self.recent_errors),
        }


# =============================================================================
# Performance Monitoring
# =============================================================================

@dataclass
class PerformanceMonitor:
    """Monitor LLM call performance."""
    
    latencies: List[float] = field(default_factory=list)
    slow_calls: List[Dict] = field(default_factory=list)
    slow_threshold_ms: float = 5000.0  # 5 seconds
    
    async def track_performance(self, result):
        """Hook to track call performance."""
        latency_ms = result.elapsed_ms
        self.latencies.append(latency_ms)
        
        # Track slow calls
        if latency_ms > self.slow_threshold_ms:
            slow_call = {
                "timestamp": datetime.now().isoformat(),
                "call_id": result.context.call_id,
                "model": result.input.model if result.input else "unknown",
                "latency_ms": round(latency_ms, 2),
            }
            self.slow_calls.append(slow_call)
            
            logger.warning(
                json.dumps({
                    "event": "slow_llm_call",
                    **slow_call,
                })
            )
        
        # Periodic performance summary
        if len(self.latencies) % 10 == 0:  # Every 10 calls
            logger.info(
                json.dumps({
                    "event": "performance_summary",
                    "calls": len(self.latencies),
                    "avg_latency_ms": round(sum(self.latencies) / len(self.latencies), 2),
                    "min_latency_ms": round(min(self.latencies), 2),
                    "max_latency_ms": round(max(self.latencies), 2),
                    "p95_latency_ms": round(sorted(self.latencies)[int(len(self.latencies) * 0.95)], 2) if len(self.latencies) > 0 else 0,
                    "slow_calls_count": len(self.slow_calls),
                })
            )
    
    def get_summary(self) -> Dict:
        """Get performance summary."""
        if not self.latencies:
            return {"calls": 0}
        
        sorted_latencies = sorted(self.latencies)
        return {
            "calls": len(self.latencies),
            "avg_latency_ms": round(sum(self.latencies) / len(self.latencies), 2),
            "min_latency_ms": round(min(self.latencies), 2),
            "max_latency_ms": round(max(self.latencies), 2),
            "p50_latency_ms": round(sorted_latencies[len(sorted_latencies) // 2], 2),
            "p95_latency_ms": round(sorted_latencies[int(len(sorted_latencies) * 0.95)], 2),
            "p99_latency_ms": round(sorted_latencies[int(len(sorted_latencies) * 0.99)], 2) if len(sorted_latencies) > 0 else 0,
            "slow_calls_count": len(self.slow_calls),
        }


# =============================================================================
# Request/Response Logging
# =============================================================================

async def log_request(call_input, context):
    """Hook to log requests."""
    logger.info(
        json.dumps({
            "event": "llm_request",
            "call_id": context.call_id,
            "model": call_input.model,
            "messages_count": len(call_input.messages),
            "tags": context.tags,
        })
    )


async def log_response(call_input, call_output, context):
    """Hook to log responses."""
    logger.info(
        json.dumps({
            "event": "llm_response",
            "call_id": context.call_id,
            "model": call_input.model,
            "finish_reason": call_output.finish_reason,
            "response_length": len(call_output.text or ""),
        })
    )


# =============================================================================
# Main Example
# =============================================================================

async def main():
    """Run production monitoring example."""
    print("=== Production Monitoring Example ===\n")
    
    # Initialize monitoring components
    cost_tracker = CostTracker(daily_budget=100.0)
    error_alerter = ErrorAlerter()
    perf_monitor = PerformanceMonitor()
    
    # Register hooks to production scope
    hookedllm.scope("production").before(log_request)
    hookedllm.scope("production").after(cost_tracker.track_cost)
    hookedllm.scope("production").after(log_response)
    hookedllm.scope("production").error(error_alerter.handle_error)
    hookedllm.scope("production").finally_(perf_monitor.track_performance)
    
    # Wrap OpenAI client with production scope
    client = hookedllm.wrap(AsyncOpenAI(), scope="production")
    
    # Simulate production workload
    print("Simulating production workload...\n")
    
    test_prompts = [
        "Explain quantum computing in simple terms.",
        "Write a haiku about programming.",
        "What are the SOLID principles?",
        "Summarize the benefits of async programming.",
        "Explain dependency injection.",
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"[{i}/{len(test_prompts)}] Processing: {prompt[:50]}...")
        
        try:
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                extra_body={
                    "hookedllm_tags": ["production", "example"],
                    "hookedllm_metadata": {
                        "request_id": f"req_{i}",
                        "user_tier": "free",
                    }
                }
            )
            print(f"✓ Response: {response.choices[0].message.content[:100]}...\n")
        
        except Exception as e:
            print(f"✗ Error: {e}\n")
        
        # Small delay between calls
        await asyncio.sleep(0.5)
    
    # Print final summary
    print("\n" + "=" * 70)
    print("PRODUCTION MONITORING SUMMARY")
    print("=" * 70)
    
    print("\n📊 Cost Tracking:")
    cost_summary = cost_tracker.get_summary()
    for key, value in cost_summary.items():
        print(f"  {key}: {value}")
    
    print("\n⚡ Performance:")
    perf_summary = perf_monitor.get_summary()
    for key, value in perf_summary.items():
        print(f"  {key}: {value}")
    
    print("\n🚨 Errors:")
    error_summary = error_alerter.get_summary()
    for key, value in error_summary.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 70)
    print("\n💡 In production, you would:")
    print("  - Send alerts to Slack/PagerDuty")
    print("  - Store metrics in time-series DB (Prometheus)")
    print("  - Send logs to centralized logging (ELK, Datadog)")
    print("  - Create dashboards for visualization (Grafana)")
    print("  - Set up anomaly detection")
    print("  - Implement rate limiting based on budgets")


if __name__ == "__main__":
    # Note: Set OPENAI_API_KEY environment variable
    # export OPENAI_API_KEY=your-key-here
    asyncio.run(main())
