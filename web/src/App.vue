<script setup>
import { ref, computed, onMounted } from 'vue'
import ChartCard from './components/ChartCard.vue'

const dados = ref(null)
const abaAtiva = ref('experiencia')

const CORES = ['#d97706', '#0d9488', '#ea580c', '#2563eb', '#9333ea', '#16a34a', '#e11d48']

onMounted(async () => {
  const res = await fetch('/visitantes.json')
  dados.value = await res.json()
})

// Helpers para montar gráficos ECharts
const barHorizontal = (lista, cor = '#d97706', limite = 10) => {
  const itens = [...(lista || [])].slice(0, limite).reverse()
  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 12, right: 28, top: 8, bottom: 8, containLabel: true },
    xAxis: { type: 'value', splitLine: { lineStyle: { color: '#f5f5f4' } } },
    yAxis: {
      type: 'category',
      data: itens.map((i) => i.label),
      axisLabel: { width: 150, overflow: 'truncate', color: '#44403c' },
    },
    series: [
      {
        type: 'bar',
        data: itens.map((i) => i.value),
        itemStyle: { color: cor, borderRadius: [0, 6, 6, 0] },
        label: { show: true, position: 'right', color: '#57534e', fontSize: 12 },
      },
    ],
  }
}

const donut = (lista) => ({
  color: CORES,
  tooltip: { trigger: 'item', formatter: '{b}: <b>{c}</b> ({d}%)' },
  legend: { bottom: 0, textStyle: { color: '#57534e', fontSize: 12 } },
  series: [
    {
      type: 'pie',
      radius: ['45%', '72%'],
      center: ['50%', '43%'],
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      data: (lista || []).map((i) => ({ name: i.label, value: i.value })),
    },
  ],
})

const imprimir = () => window.print()

const abas = [
  { id: 'experiencia', label: 'Experiência & Economia' },
  { id: 'perfil', label: 'Perfil do Público' },
  { id: 'turismo', label: 'Turismo & Hospedagem' },
  { id: 'sugestoes', label: 'Voz do Visitante' },
]
</script>

<template>
  <div class="min-h-screen bg-stone-50 text-stone-800 pb-16">
    <!-- Cabeçalho -->
    <header class="bg-white border-b border-stone-200 sticky top-0 z-10">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 py-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-amber-600">
            Relatório Interativo • 2026
          </span>
          <h1 class="text-xl sm:text-2xl font-bold text-stone-900">
            Festival Gastronômico — Visitantes
          </h1>
        </div>
        <button
          @click="imprimir"
          class="print:hidden px-4 py-2 text-sm font-medium rounded-full bg-stone-900 text-white hover:bg-stone-700 transition cursor-pointer"
        >
          Salvar PDF
        </button>
      </div>
    </header>

    <main v-if="dados" class="max-w-6xl mx-auto px-4 sm:px-6 pt-8 space-y-8">
      <!-- Big Numbers -->
      <section class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Total de Entrevistados</p>
          <p class="text-3xl font-bold text-stone-900 mt-1">
            {{ dados.resumo.totalVisitantes.toLocaleString('pt-BR') }}
          </p>
        </div>
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Recomendariam com certeza</p>
          <p class="text-3xl font-bold text-emerald-600 mt-1">
            {{ dados.resumo.percentualRecomendaria }}%
          </p>
        </div>
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Pretendem retornar</p>
          <p class="text-3xl font-bold text-amber-600 mt-1">
            {{ dados.resumo.percentualRetornaria }}%
          </p>
        </div>
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Visitantes hospedados</p>
          <p class="text-3xl font-bold text-sky-600 mt-1">
            {{ dados.resumo.percentualHospedados }}%
          </p>
          <p class="text-xs text-stone-400 mt-0.5">{{ dados.resumo.totalHospedados }} pessoas</p>
        </div>
      </section>

      <!-- Navegação -->
      <nav class="print:hidden flex flex-wrap gap-2">
        <button
          v-for="aba in abas"
          :key="aba.id"
          @click="abaAtiva = aba.id"
          :class="[
            'px-4 py-2 rounded-full text-sm font-medium transition cursor-pointer',
            abaAtiva === aba.id
              ? 'bg-amber-600 text-white shadow-sm'
              : 'bg-white text-stone-600 border border-stone-200 hover:bg-stone-100',
          ]"
        >
          {{ aba.label }}
        </button>
      </nav>

      <!--  Experiência -->
      <section v-if="abaAtiva === 'experiencia'" class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="O que os visitantes mais gostaram"
          subtitle="Múltipla escolha — total de menções"
          :option="barHorizontal(dados.experiencia.aspectosGostou, '#d97706')"
        />
        <ChartCard
          title="Como conheceram o festival"
          subtitle="Principais canais de divulgação"
          :option="barHorizontal(dados.experiencia.comoConheceu, '#0d9488')"
        />
        <ChartCard
          title="Gasto médio por dia"
          :option="barHorizontal(dados.experiencia.gastoPorDia, '#ea580c')"
        />
        <ChartCard
          title="Iniciativa de restrição de garrafas"
          subtitle="Avaliação dos visitantes"
          :option="donut(dados.experiencia.iniciativaGarrafas)"
        />
      </section>

      <!--  Perfil -->
      <section v-if="abaAtiva === 'perfil'" class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Principais cidades de origem"
          subtitle="Top 10 cidades"
          :option="barHorizontal(dados.perfil.topCidades, '#2563eb', 10)"
        />
        <ChartCard
          title="Faixa etária"
          :option="barHorizontal(dados.perfil.faixaEtaria, '#9333ea')"
        />
        <ChartCard title="Gênero" :option="donut(dados.perfil.genero)" />
        <ChartCard
          title="Renda familiar"
          :option="barHorizontal(dados.perfil.renda, '#16a34a')"
        />
      </section>

      <!--  Turismo -->
      <section v-if="abaAtiva === 'turismo'" class="space-y-6">
        <div class="bg-amber-50 border border-amber-200/80 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p class="text-sm font-semibold text-amber-900">Recorte de Turismo & Hospedagem</p>
            <p class="text-xs text-amber-800/80 mt-0.5">
              Dados calculados sobre os {{ dados.resumo.totalHospedados }} visitantes que se hospedaram na região.
            </p>
          </div>
          <div class="bg-white px-4 py-2 rounded-xl border border-amber-200 text-right">
            <p class="text-xs text-stone-500">Média por hospedagem</p>
            <p class="text-xl font-bold text-amber-700">
              {{ dados.turismo.mediaPessoasHospedadas }} pessoas
            </p>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ChartCard
            title="Tipo de hospedagem"
            :option="donut(dados.turismo.tipoHospedagem)"
          />
          <ChartCard
            title="Local da hospedagem"
            :option="barHorizontal(dados.turismo.localHospedagem, '#0284c7')"
          />
        </div>
      </section>

      <!-- Sugestões -->
      <section v-if="abaAtiva === 'sugestoes'" class="space-y-4">
        <p class="text-sm text-stone-500">
          Exibindo amostra de {{ dados.sugestoes.amostra.length }} de
          <strong>{{ dados.sugestoes.totalValidas }}</strong> sugestões válidas coletadas.
        </p>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <blockquote
            v-for="(texto, i) in dados.sugestoes.amostra"
            :key="i"
            class="bg-white p-4 rounded-xl border border-stone-200/80 text-sm text-stone-700 shadow-sm"
          >
            “{{ texto }}”
          </blockquote>
        </div>
      </section>
    </main>
  </div>
</template>