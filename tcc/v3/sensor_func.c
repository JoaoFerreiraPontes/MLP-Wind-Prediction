/* Sensor virtual de carga: MLP 4-128-64-5
   entradas: v100, v100-v40, sen e cos da hora
   saidas: momento flapwise medio, amplitude 1P, empuxo,
           momento de inclinacao do rotor e potencia aerodinamica */
static void sensor(const float *x, float *y){
  float a0[4], a1[128], a2[64];
  int i, j;
  for(i = 0; i < 4; i++) a0[i] = (x[i] - MU[i]) / SD[i];          /* padronizacao */
  for(j = 0; j < 128; j++){                                        /* camada oculta 1, ReLU */
    float s = B0[j];
    for(i = 0; i < 4; i++) s += a0[i] * W0[i*128 + j];
    a1[j] = s > 0 ? s : 0;
  }
  for(j = 0; j < 64; j++){                                         /* camada oculta 2, ReLU */
    float s = B1[j];
    for(i = 0; i < 128; i++) s += a1[i] * W1[i*64 + j];
    a2[j] = s > 0 ? s : 0;
  }
  for(j = 0; j < 5; j++){                                          /* saida linear e escala fisica */
    float s = B2[j];
    for(i = 0; i < 64; i++) s += a2[i] * W2[i*5 + j];
    y[j] = s * YSD[j] + YMU[j];
  }
}
