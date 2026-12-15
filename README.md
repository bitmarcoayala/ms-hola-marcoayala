# ms-hola

Microservicio expuesto con una Route. `GET /hola` llama a `ms-chao` y responde con lo que le contestó.

| Endpoint     | Respuesta                                   |
|--------------|---------------------------------------------|
| `GET /hola`  | `hola -> chao` (llama a `${CHAO_URL}/chao`) |
| `GET /live`  | `ok`                                        |

La URL de ms-chao no está en el código: se lee de la variable `CHAO_URL`,
que en el clúster llega del ConfigMap (`http://ms-chao:8000`).

## Prueba local (con ms-chao corriendo en el 8001)

```bash
CHAO_URL=http://localhost:8001 python main.py
curl localhost:8000/hola     # hola -> chao
curl localhost:8000/live     # ok

docker build -t ms-hola .
docker run --rm -p 8000:8000 -e CHAO_URL=http://host.docker.internal:8001 ms-hola
```

## Despliegue

- Manifiestos en `k8s/`: ConfigMap (con `CHAO_URL`), Deployment, Service, HPA (1–3 réplicas)
  y Route con `tls.termination: edge`.
- Pipeline `.github/workflows/ci-cd.yml` en cada push a `main`:
  1. **build**: construye y sube `marcoayala/ms-hola-imagen:<github.sha>` a Docker Hub.
  2. **deploy**: `oc apply -f k8s/`, `oc set image` al tag del commit y `oc rollout status`.
- Secrets del repo: `DOCKERHUB_PAT`, `OPENSHIFT_SERVER`, `OPENSHIFT_TOKEN`, `OPENSHIFT_NAMESPACE`.

URL pública: `oc get route ms-hola` → `https://<host>/hola`.

## Imagen en Docker Hub

- Repositorio: `marcoayala/ms-hola-imagen`
- Tag: el SHA del commit (`${{ github.sha }}`). No se usa `latest`.
- `k8s/deployment.yaml` tiene fijo el último tag generado por el pipeline; en cada push el
  pipeline cambia la imagen al nuevo SHA con `oc set image`.
