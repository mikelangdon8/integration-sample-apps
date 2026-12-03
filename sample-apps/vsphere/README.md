# vSphere sample app

This sample application creates an Ubuntu VM that runs a vCenter simulator and Alloy. Alloy collects metrics from the simulator with the vSphere integration's filtered metrics snippet, and receives the simulator's forwarded logs with the integration's logs snippet.

vSphere is licensed software, so the sample app runs a simulator in its place. The simulator in `vcsim/` is built on govmomi's `simulator` package, v0.56.2, the package behind govmomi's `vcsim`. Its responses match no single vSphere release, so the sample app doesn't test a particular vSphere version.

Alloy runs the vSphere integration's filtered metrics snippet and logs snippet from version 1.1.0 of the integration. Update `jinja/templates/cloud-init-template.yaml` when either snippet changes. `tests/metrics/integration` lists every metric the integration reads.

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
   Execute `make defaultconfig` to create a template file with default configuration variables. Modify `jinja/variables/cloud-init.yaml` to connect Alloy to an external Prometheus compatible TSDB and a Loki instance.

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
- `loki_pass`: Your Loki password.
- `loki_user`: Your Loki username.
- `loki_url`: URL for Loki push endpoint (e.g., `http://your-loki-instance:3100/loki/api/v1/push`).

## Simulated inventory

The simulator has one datacenter with two clusters of three hosts each, one standalone host, one resource pool on each cluster and on the standalone host, two VMs in each resource pool, and two local datastores. Each VM has 2 vCPUs and 1024 MB of memory. It listens on port 8989 with the user `sim` and the password `sim`.

## Simulated data

The simulator changes these from govmomi's `vcsim`:

- Performance counters return generated samples that drift over 10 to 20 minutes. Each host, VM and device follows its own curve.
- A request for all instances returns a series for each device beside the entity-wide series, as vCenter does: each physical NIC and disk on a host, each virtual NIC, virtual disk and vCPU on a VM. Average disk latency and virtual disk counters have per-device series only.
- Host, VM and resource pool quick stats change every 20 seconds. A resource pool's quick stats are the sum of its VMs'. Every third VM has ballooned and swapped memory.
- A cluster's CPU and memory capacity is the sum of its hosts'.

The simulator has no vSAN performance manager. Alloy logs a vSAN scrape error on every scrape, and collects the other metrics.

## Simulated logs

The simulator forwards logs to Alloy's syslog listener on port 1514 over TCP, as vCenter does when remote syslog forwarding is configured. It sends a line every 1 to 4 seconds as RFC 5424 messages from the host `vcenter.sample.local`, tagged `vpxd-main`, `vpxd-svcs-main`, `applmgmt` or `analytics`, at a mix of levels. Each message body follows the format of that service's log file on the appliance. `applmgmt` lines use both the vCenter 7 and 8 format and the vCenter 9.1 format.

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
