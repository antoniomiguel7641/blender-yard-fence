# Yard Fence em português

![Três modelos de cerca gerados no Blender](preview.png)

## Instalação

1. Extraia o ZIP do projeto. No Blender, abra **Edit > Preferences > Add-ons**.
2. No menu do canto superior direito, escolha **Install from Disk**, selecione apenas **yard_fence.py** e ative o complemento.
3. No modo Objeto, coloque o cursor 3D onde deseja o centro da base da cerca. Com o mouse sobre a área 3D, pressione **N** e abra a aba **Yard**.
4. Clique em um modelo e pressione **F9** antes de fazer outra operação. Para ver os veios da madeira, use **Material Preview** ou **Rendered**.

## Um quintal abandonado

Escolha **Abandoned yard**. Ajuste **Boards** para 28, **Height** para 2 e **Broken chance** para 0,32. Mude **Seed** para variar as tábuas quebradas sem alterar a largura. Para remover uma tábua, entre no modo de edição, desmarque tudo, passe o mouse sobre ela, pressione **L** e exclua os vértices selecionados.

## Um portão animado

Escolha **Cedar gate**. Em **F9**, ajuste **Opening** para testar a abertura. O portão exige pelo menos oito tábuas. Para animar depois, selecione o objeto filho **Gate** no Outliner. Insira um quadro-chave de rotação local Z em 0° e outro em -90° em um quadro posterior. A origem já fica na dobradiça.

## Uso na Unreal Engine

Selecione a cerca e o portão para exportar as duas malhas. Os materiais procedurais do Blender precisam ser recriados na Unreal ou convertidos em texturas após criar as UVs. Configure as colisões no projeto. Desative **Soft edges** se quiser reduzir a quantidade de polígonos.
