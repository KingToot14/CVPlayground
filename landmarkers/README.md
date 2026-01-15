# Landmarkers

## Usage
To re-build the protobuf for Python, run the following command in the `landmarkers/` directory

```shell
python -m grpc_tools.protoc -I./proto --python_out=./proto --pyi_out=./proto --grpc_python_out=./proto ./proto/landmarker.proto
```