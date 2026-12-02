# vSphere sample app

This sample application creates an Ubuntu VM that runs govmomi's vCenter simulator, `vcsim`, and Alloy. Alloy collects metrics from the simulator with the vSphere integration's filtered metrics snippet.

vSphere is licensed software, so the sample app runs a simulator in its place. `vcsim` is built from govmomi v0.56.2. Its responses match no single vSphere release, so the sample app doesn't test a particular vSphere version.

Alloy runs the vSphere integration's filtered metrics snippet from version 1.1.0 of the integration. Update `jinja/templates/cloud-init-template.yaml` when the snippet changes.

`tests/metrics/integration` lists every metric the integration reads. The simulator doesn't produce these, so they stay empty:

- `vcenter_host_disk_latency_avg_milliseconds` and `vcenter_vm_disk_latency_avg_milliseconds`
- `vcenter_host_network_packet_error_rate` and `vcenter_vm_network_packet_drop_rate`
- `vcenter_vm_memory_utilization_percent`
- `vcenter_resource_pool_cpu_usage_MHz` and `vcenter_resource_pool_memory_usage_mebibytes`

## Prerequisites

Before you begin, ensure you have the following installed:

- [Multipass](https://multipass.run/)
- Docker (for rendering the cloud-init configuration)
- Git (for cloning the repository)

## Quick Start for new users

To get started with the sample app, follow these steps:

1. **Clone the repository**:
   ```sh
   git clone https://github.com/grafana/integration-sample-apps.git
   cd integration-sample-apps/sample-apps/vsphere
   ```

2. **Set up default config**:
   Execute `make defaultconfig` to create a template file with default configuration variables. Modify `jinja/variables/cloud-init.yaml` to connect Alloy to an external Prometheus compatible TSDB.

3. **Render cloud-init configuration**:
   Run `make render-config` to generate the `cloud-init.yaml` file based on your configuration.

4. **Create and set up VMs**:
   Use `make run` to start the vSphere sample app.

5. **Stop and clean Up**:
   Use `make stop` to clean up the VM and `make clean` to remove temporary files.

## Make commands

- `make defaultconfig`: Initializes the configuration file with default values for cloud-init templates.
- `make render-config`: Generates the `cloud-init.yaml` configuration file using the defined variables.
- `make run`: Creates the VM, then builds and starts the simulator.
- `make stop`: Stops and deletes the VM.
- `make clean`: Removes the rendered configuration files.

## Default configuration variables

- `prom_pass`: Your Prometheus password.
- `prom_user`: Your Prometheus username.
- `prom_url`: URL for Prometheus push endpoint (e.g., `http://your-prometheus-instance:9090/api/v1/push`).

## Simulated inventory

The simulator has one datacenter with two clusters of three hosts each, one standalone host, one resource pool on each cluster and on the standalone host, two VMs in each resource pool, and two local datastores. It listens on port 8989 with the user `sim` and the password `sim`.

The simulator has no vSAN performance manager. Alloy logs a vSAN scrape error on every scrape, and collects the other metrics.

## Validating services

### vcsim
- **Check the container**: Confirm that the simulator is running.
  ```bash
  sudo docker compose -f ~/vcsim/docker-compose.vcsim.yml ps
  ```

### Alloy
- **Check service status**: Confirm that Alloy is running.
  ```bash
  systemctl status alloy.service
  ```
- **Review configuration**: Verify the configuration in `/etc/alloy/config.alloy` is correct.
- **Check logs**: Review Alloy logs for any connectivity or configuration issues.
  ```bash
  journalctl -u alloy.service
  ```
