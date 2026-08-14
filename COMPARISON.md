# HookedLLM vs Alternatives

A honest comparison of HookedLLM with other LLM observability tools.

## Quick Comparison Table

| Feature | HookedLLM | LangSmith | Weights & Biases | Phoenix | OpenLLMetry |
|---------|-----------|-----------|------------------|---------|-------------|
| **Pricing** | Free, OSS | Paid ($39-$399/mo) | Paid | Free, OSS | Free, OSS |
| **Dependencies** | Zero core deps | Full platform | Full platform | Moderate | OTel stack |
| **Setup Time** | < 5 min | ~30 min | ~30 min | ~15 min | ~20 min |
| **Self-Hosted** | ✅ Yes | ❌ No | ❌ No | ✅ Yes | ✅ Yes |
| **Async-First** | ✅ Native | ⚠️ Limited | ⚠️ Limited | ⚠️ Limited | ✅ Yes |
| **Scoped Isolation** | ✅ Yes | ❌ No | ❌ No | ❌ No | ❌ No |
| **DI/Testing** | ✅ Full support | ❌ Limited | ❌ Limited | ❌ Limited | ⚠️ Partial |
| **UI Dashboard** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes | ⚠️ Via Grafana |
| **Multi-Provider** | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes |
| **Learning Curve** | Low | Medium | High | Medium | Medium |
| **Best For** | Devs, startups | Teams, enterprise | ML teams | ML engineers | OTel users |

## Detailed Comparisons

### vs LangSmith (by LangChain)

**LangSmith Strengths:**
- ✅ Full-featured platform with UI
- ✅ Tight LangChain integration
- ✅ Advanced tracing and debugging
- ✅ Team collaboration features
- ✅ Enterprise support

**LangSmith Weaknesses:**
- ❌ Paid only (starts at $39/month)
- ❌ Requires account and cloud service
- ❌ Heavy dependencies
- ❌ Longer setup time
- ❌ Not ideal for non-LangChain projects

**When to use HookedLLM instead:**
- You want free, open-source solution
- You prefer self-hosted/local-first
- You don't use LangChain
- You need lightweight integration
- You want full control over data

**When to use LangSmith instead:**
- You're heavily invested in LangChain
- You need a full observability platform
- You want hosted solution
- Budget allows for paid tools
- You need team collaboration features

---

### vs Weights & Biases (W&B)

**W&B Strengths:**
- ✅ Comprehensive ML platform
- ✅ Beautiful UI and visualizations
- ✅ Experiment tracking
- ✅ Model registry
- ✅ Strong community and docs

**W&B Weaknesses:**
- ❌ Paid (free tier limited)
- ❌ Heavy platform with many features
- ❌ Requires account
- ❌ Not LLM-focused (general ML tool)
- ❌ Can be overkill for simple use cases

**When to use HookedLLM instead:**
- You only need LLM observability (not full ML platform)
- You want lightweight solution
- You prefer code-first approach
- You need fast setup
- You want zero-dependency core

**When to use W&B instead:**
- You need full ML experiment tracking
- You're tracking models, datasets, artifacts
- You want hosted platform
- You need team collaboration
- Budget allows for comprehensive platform

---

### vs Phoenix (by Arize)

**Phoenix Strengths:**
- ✅ Free and open source
- ✅ Nice UI for tracing
- ✅ Good LLM support
- ✅ Active development
- ✅ Self-hosted

**Phoenix Weaknesses:**
- ❌ Requires running separate service
- ❌ More complex setup
- ❌ Heavier dependencies
- ❌ No scoped isolation
- ❌ Limited testing support

**When to use HookedLLM instead:**
- You don't need UI dashboard
- You want minimal setup (no separate service)
- You need scoped isolation
- You want full DI/testing support
- You prefer code-first approach

**When to use Phoenix instead:**
- You need UI for visualization
- You want tracing UI out of the box
- You're okay running separate service
- You need advanced analytics

---

### vs OpenLLMetry

**OpenLLMetry Strengths:**
- ✅ Free and open source
- ✅ Based on OpenTelemetry standard
- ✅ Good for existing OTel users
- ✅ Broad integrations
- ✅ Standard-based approach

**OpenLLMetry Weaknesses:**
- ❌ Requires OTel infrastructure
- ❌ More complex setup
- ❌ Steeper learning curve
- ❌ No scoped isolation
- ❌ Heavier stack

**When to use HookedLLM instead:**
- You don't have OTel infrastructure
- You want simpler setup
- You need scoped isolation
- You want minimal dependencies
- You prefer Python-native approach

**When to use OpenLLMetry instead:**
- You already use OpenTelemetry
- You need standard-based approach
- You have OTel infrastructure
- You want broad ecosystem compatibility

---

## Key Differentiators

### 1. Scoped Isolation (Unique to HookedLLM)

**Problem**: Other tools apply hooks/tracing globally, causing interference between different parts of your application.

**HookedLLM Solution**:
```python
# Evaluation scope with heavy hooks
hookedllm.scope("evaluation").after(expensive_eval)
eval_client = hookedllm.wrap(AsyncOpenAI(), scope="evaluation")

# Production scope with lightweight hooks
hookedllm.scope("production").after(simple_logger)
prod_client = hookedllm.wrap(AsyncOpenAI(), scope="production")

# No interference! Each client only runs its scope's hooks
```

**Why it matters**: Prevents hooks from running where they shouldn't, reducing overhead and complexity.

---

### 2. Zero Dependencies (Core)

**HookedLLM Core**: Zero dependencies
**Others**: Require SDKs, platforms, or heavy stacks

**Why it matters**: 
- Smaller package size
- Faster installation
- Fewer security vulnerabilities
- Less maintenance burden
- Optional dependencies only when needed

---

### 3. Testing-First Design

**HookedLLM**: Full dependency injection, protocol-based

```python
# Easy to test - mock any component
mock_executor = Mock(spec=HookExecutor)
ctx = hookedllm.create_context(executor=mock_executor)
# Test in isolation
```

**Others**: Testing is an afterthought

**Why it matters**: Makes your LLM applications testable without hitting real APIs.

---

### 4. Async-Native

**HookedLLM**: Built for `async`/`await` from day one

**Others**: Often bolted on or limited async support

**Why it matters**: Modern LLM SDKs are async. HookedLLM works naturally with them.

---

## Use Case Decision Tree

### Choose HookedLLM if:
- ✅ You want lightweight, code-first observability
- ✅ You need scoped isolation between contexts
- ✅ You prefer self-hosted/local-first
- ✅ You want zero dependencies (core)
- ✅ You need full testing/DI support
- ✅ You're building with async Python
- ✅ Budget is limited or you prefer OSS
- ✅ Quick setup is important

### Choose LangSmith if:
- ✅ You use LangChain heavily
- ✅ You need full platform with UI
- ✅ Budget allows for paid tools ($39+/mo)
- ✅ You want hosted solution
- ✅ Team collaboration is important

### Choose W&B if:
- ✅ You need full ML experiment tracking
- ✅ You're tracking more than just LLMs
- ✅ Budget allows for comprehensive platform
- ✅ You want beautiful UI and visualizations
- ✅ You need model registry and artifacts

### Choose Phoenix if:
- ✅ You want OSS with UI
- ✅ You're okay running separate service
- ✅ You need tracing visualization
- ✅ You want self-hosted dashboard

### Choose OpenLLMetry if:
- ✅ You already use OpenTelemetry
- ✅ You have OTel infrastructure
- ✅ Standards-based approach is important
- ✅ You need broad ecosystem compatibility

---

## Migration Guides

### From LangSmith to HookedLLM

**Before (LangSmith)**:
```python
from langsmith import Client
from langsmith.wrappers import wrap_openai

client = Client()
openai_client = wrap_openai(AsyncOpenAI())
```

**After (HookedLLM)**:
```python
import hookedllm
from openai import AsyncOpenAI

# Define hooks for what you need
async def log_call(call_input, call_output, context):
    print(f"Model: {call_input.model}, Tokens: {call_output.usage.get('total_tokens')}")

hookedllm.after(log_call)
client = hookedllm.wrap(AsyncOpenAI())
```

**Benefits**:
- No account required
- No external service
- Free and open source
- Full control over data
- Easier testing

---

### From OpenLLMetry to HookedLLM

**Before (OpenLLMetry)**:
```python
from opentelemetry.instrumentation.openai import OpenAIInstrumentor

OpenAIInstrumentor().instrument()
# Requires OTel setup, exporters, etc.
```

**After (HookedLLM)**:
```python
import hookedllm
from openai import AsyncOpenAI

# Simpler - just define what you need
hookedllm.finally_(track_metrics)
client = hookedllm.wrap(AsyncOpenAI())
```

**Benefits**:
- No OTel infrastructure required
- Simpler setup
- Lighter dependencies
- More Pythonic

---

## Cost Comparison

### HookedLLM
- **Setup**: Free
- **Usage**: Free (open source)
- **Hosting**: Self-hosted (your infrastructure)
- **Total**: $0/month + your infrastructure costs

### LangSmith
- **Free Tier**: 5K traces/month
- **Developer**: $39/month (50K traces)
- **Team**: $199/month (500K traces)
- **Enterprise**: Custom pricing

### Weights & Biases
- **Free Tier**: Limited (100GB storage)
- **Team**: $50/user/month
- **Enterprise**: Custom pricing

### Phoenix (Arize)
- **Setup**: Free (open source)
- **Usage**: Free
- **Hosting**: Self-hosted (your infrastructure)
- **Total**: $0/month + your infrastructure costs

### OpenLLMetry
- **Setup**: Free (open source)
- **Usage**: Free
- **Backend**: Depends on OTel backend choice
- **Total**: $0-$? (depends on backend)

---

## Performance Comparison

### Overhead per LLM call

| Tool | Overhead | Notes |
|------|----------|-------|
| **HookedLLM** | ~1-2ms | Minimal wrapper |
| **LangSmith** | ~5-10ms | Network call to service |
| **W&B** | ~10-20ms | Heavy tracking |
| **Phoenix** | ~3-5ms | Local tracing |
| **OpenLLMetry** | ~2-5ms | OTel overhead |

*Benchmarks are approximate and depend on hook/tracer complexity*

---

## Conclusion

**HookedLLM is best for:**
- Developers who want lightweight, code-first observability
- Startups and indie hackers (free, OSS)
- Projects requiring scoped isolation
- Async Python applications
- Teams valuing testing and DI

**Consider alternatives if:**
- You need a full UI dashboard (Phoenix, LangSmith)
- You're heavily invested in specific ecosystem (LangSmith for LangChain)
- You need hosted platform (LangSmith, W&B)
- You already have OTel infrastructure (OpenLLMetry)

**The Bottom Line**: HookedLLM trades UI and hosted convenience for simplicity, speed, control, and cost. It's the "developer's choice" for LLM observability.

---

## Questions?

- 📚 [Documentation](https://cepstrumlabs.github.io/hookedllm/)
- 💬 [GitHub Discussions](https://github.com/mkarots/hookedllm/discussions)
- 🐛 [Issues](https://github.com/mkarots/hookedllm/issues)
