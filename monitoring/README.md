# Monitoring
- Install kube-prometheus-stack with Helm, then apply servicemonitor.yaml and prometheus-rules.yaml.
- Grafana: import Kubernetes / Compute Resources dashboards; filter namespace=orders.
- Sample PromQL:
  - Pod restarts: `sum(kube_pod_container_status_restarts_total{namespace="orders"})`
  - CPU by pod: `sum(rate(container_cpu_usage_seconds_total{namespace="orders"}[5m])) by (pod)`
  - Memory: `sum(container_memory_working_set_bytes{namespace="orders"}) by (pod)`
- Azure side: AKS oms_agent sends logs/metrics to Log Analytics; query with KQL, e.g.
  `KubePodInventory | where Namespace == "orders" | summarize count() by PodStatus`
  Create Azure Monitor alerts on node CPU/memory and pod restarts; route to email/Teams action group.
