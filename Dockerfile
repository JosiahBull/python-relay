FROM python:3.13-alpine
COPY --chmod=0444 relay.py /relay.py
RUN python3 -I -c "import ast; ast.parse(open('/relay.py').read())"
USER 65532:65532
CMD ["python3","-I","-B","/relay.py"]
