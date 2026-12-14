<script setup>
import { ref, onMounted } from 'vue'
import ChartCard from './components/ChartCard.vue'


const dadosVisitantes = ref(null)
const dadosEmpreendedores = ref(null)
const publicoAtivo = ref('visitantes') // 'visitantes' | 'empreendedores'
const abaAtiva = ref('experiencia')

const CORES = ['#d97706', '#0d9488', '#ea580c', '#2563eb', '#9333ea', '#16a34a', '#e11d48']

onMounted(async () => {
  const resVis = await fetch('/visitantes.json')
  dadosVisitantes.value = await resVis.json()

  try {
    const resEmp = await fetch('/empreendedores.json')
    if (resEmp.ok) dadosEmpreendedores.value = await resEmp.json()
  } catch {
    // Ainda não gerado
  }
})


const formatarPct = (valor, total) => {
  if (!total) return '0,0%'
  return `${((valor / total) * 100).toFixed(1).replace('.', ',')}%`
}

const labelPctValor = (total, position = 'right') => ({
  show: true,
  position,
  formatter: (p) =>
    `{pct|${formatarPct(p.value, total)}} {val|(${Number(p.value).toLocaleString('pt-BR')})}`,
  rich: {
    pct: {
      fontWeight: 'bold',
      color: '#292524',
      fontSize: 12,
    },
    val: {
      fontWeight: 'normal',
      color: '#78716c',
      fontSize: 12,
    },
  },
})

const tooltipPctValor = (total) => ({
  trigger: 'axis',
  axisPointer: { type: 'shadow' },
  formatter: (params) => {
    const p = params[0]
    return `${p.name}: <b>${formatarPct(p.value, total)}</b> (${Number(p.value).toLocaleString('pt-BR')})`
  },
})

const isMobile = () => window.innerWidth < 640

// Para rankings (ordena do maior para o menor no topo)
const barRanking = (lista, cor = '#d97706', limite = 10) => {
  const todos = lista || []
  const total = todos.reduce((acc, i) => acc + i.value, 0)
  const itens = [...todos].slice(0, limite).reverse()
  const mobile = isMobile()

  return {
    tooltip: tooltipPctValor(total),
    grid: { left: 8, right: mobile ? 85 : 100, top: 8, bottom: 8, containLabel: true },
    xAxis: { type: 'value', show: false },
    yAxis: {
      type: 'category',
      data: itens.map((i) => i.label),
      axisLine: { lineStyle: { color: '#e7e5e4' } },
      axisTick: { show: false },
      axisLabel: {
        width: mobile ? 110 : 170,
        overflow: 'truncate',
        color: '#44403c',
        fontSize: mobile ? 11 : 12,
      },
    },
    series: [
      {
        type: 'bar',
        data: itens.map((i) => i.value),
        itemStyle: { color: cor, borderRadius: [0, 6, 6, 0] },
        label: labelPctValor(total, 'right'),
      },
    ],
  }
}

// Para escalas progressivas (faixa etária, renda, gasto, escolaridade, qtd pessoas)
const barProgressiva = (lista, cor = '#ea580c') => {
  const todos = lista || []
  const total = todos.reduce((acc, i) => acc + i.value, 0)
  const itens = [...todos].reverse()
  const mobile = isMobile()

  return {
    tooltip: tooltipPctValor(total),
    grid: { left: 8, right: mobile ? 85 : 100, top: 8, bottom: 8, containLabel: true },
    xAxis: { type: 'value', show: false },
    yAxis: {
      type: 'category',
      data: itens.map((i) => i.label),
      axisLine: { lineStyle: { color: '#e7e5e4' } },
      axisTick: { show: false },
      axisLabel: {
        width: mobile ? 115 : 200,
        overflow: 'truncate',
        color: '#44403c',
        fontSize: mobile ? 11 : 12,
      },
    },
    series: [
      {
        type: 'bar',
        data: itens.map((i) => i.value),
        itemStyle: { color: cor, borderRadius: [0, 6, 6, 0] },
        label: labelPctValor(total, 'right'),
      },
    ],
  }
}

// Barras verticais (Dias de visita)
const barVertical = (lista, cor = '#0d9488', sufixo = '') => {
  const todos = lista || []
  const total = todos.reduce((acc, i) => acc + i.value, 0)

  return {
    tooltip: tooltipPctValor(total),
    grid: { left: 16, right: 16, top: 32, bottom: 24, containLabel: true },
    xAxis: {
      type: 'category',
      data: todos.map((i) => `${i.label}${sufixo}`),
      axisLabel: { color: '#44403c' },
    },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f5f5f4' } } },
    series: [
      {
        type: 'bar',
        barMaxWidth: 56,
        data: todos.map((i) => i.value),
        itemStyle: { color: cor, borderRadius: [6, 6, 0, 0] },
        label: labelPctValor(total, 'top'),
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
      radius: ['45%', '70%'],
      center: ['50%', '40%'],
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      data: (lista || []).map((i) => ({ name: i.label, value: i.value })),
    },
  ],
})

const imprimir = () => window.print()

const abasVisitantes = [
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
            Festival Gastronômico e Cultural de Aracati
          </h1>
        </div>

        <div class="print:hidden flex items-center gap-3">
          <!-- Seletor Principal: Visitantes x Empreendedores -->
          <div class="bg-stone-100 p-1 rounded-full flex text-sm font-medium">
            <button
              @click="publicoAtivo = 'visitantes'"
              :class="[
                'px-3.5 py-1.5 rounded-full transition cursor-pointer',
                publicoAtivo === 'visitantes'
                  ? 'bg-white text-stone-900 shadow-sm'
                  : 'text-stone-600 hover:text-stone-900',
              ]"
            >
              Visitantes
            </button>
            <button
              @click="publicoAtivo = 'empreendedores'"
              :class="[
                'px-3.5 py-1.5 rounded-full transition cursor-pointer',
                publicoAtivo === 'empreendedores'
                  ? 'bg-white text-stone-900 shadow-sm'
                  : 'text-stone-600 hover:text-stone-900',
              ]"
            >
              Empreendedores
            </button>
          </div>

          <button
            @click="imprimir"
            class="px-4 py-2 text-sm font-medium rounded-full bg-stone-900 text-white hover:bg-stone-700 transition cursor-pointer"
          >
            Salvar PDF
          </button>
        </div>
      </div>
    </header>

    <!-- RELATÓRIO DE VISITANTES -->
    <main v-if="publicoAtivo === 'visitantes' && dadosVisitantes" class="max-w-6xl mx-auto px-4 sm:px-6 pt-8 space-y-8">
      <!-- Big Numbers -->
      <section class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Total de Entrevistados</p>
          <p class="text-3xl font-bold text-stone-900 mt-1">
            {{ dadosVisitantes.resumo.totalVisitantes.toLocaleString('pt-BR') }}
          </p>
        </div>
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Recomendariam com certeza</p>
          <p class="text-3xl font-bold text-emerald-600 mt-1">
            {{ dadosVisitantes.resumo.percentualRecomendaria }}%
          </p>
        </div>
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Pretendem retornar</p>
          <p class="text-3xl font-bold text-amber-600 mt-1">
            {{ dadosVisitantes.resumo.percentualRetornaria }}%
          </p>
        </div>
        <div class="bg-white p-5 rounded-2xl border border-stone-200/80 shadow-sm">
          <p class="text-xs font-medium text-stone-500">Visitantes hospedados</p>
          <p class="text-3xl font-bold text-sky-600 mt-1">
            {{ dadosVisitantes.resumo.percentualHospedados }}%
          </p>
          <p class="text-xs text-stone-400 mt-0.5">{{ dadosVisitantes.resumo.totalHospedados }} pessoas</p>
        </div>
      </section>

      <!-- Sub-abas de Visitantes -->
      <nav class="print:hidden flex flex-wrap gap-2">
        <button
          v-for="aba in abasVisitantes"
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

      <!-- ABA 1: Experiência & Economia -->
      <section v-if="abaAtiva === 'experiencia'" class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="O que os visitantes mais gostaram"
          subtitle="Múltipla escolha — total de menções"
          :option="barRanking(dadosVisitantes.experiencia.aspectosGostou, '#d97706')"
        />
        <ChartCard
          title="Como conheceram o festival"
          subtitle="Principais canais de divulgação"
          :option="barRanking(dadosVisitantes.experiencia.comoConheceu, '#0d9488')"
        />
        <ChartCard
          title="Gasto médio por dia"
          subtitle="Ordem progressiva por faixa de valor"
          :option="barProgressiva(dadosVisitantes.experiencia.gastoPorDia, '#ea580c')"
        />
        <ChartCard
          title="Quantidade de dias de visita"
          :option="barVertical(dadosVisitantes.experiencia.diasVisita, '#0284c7', ' dia(s)')"
        />
        <ChartCard
          title="Pretende retornar nas próximas edições?"
          :option="donut(dadosVisitantes.experiencia.pretendeRetornar)"
        />
        <ChartCard
          title="Recomendaria o festival?"
          :option="donut(dadosVisitantes.experiencia.recomendaria)"
        />
        <ChartCard
          class="lg:col-span-2"
          title="Iniciativa de restrição de garrafas"
          subtitle="Avaliação dos visitantes sobre a medida"
          :option="barRanking(dadosVisitantes.experiencia.iniciativaGarrafas, '#16a34a')"
        />
      </section>

      <!-- ABA 2: Perfil do Público -->
      <section v-if="abaAtiva === 'perfil'" class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Principais cidades de origem"
          subtitle="Top 10 cidades"
          :option="barRanking(dadosVisitantes.perfil.topCidades, '#2563eb', 10)"
        />
        <ChartCard
          title="Faixa etária"
          :option="barProgressiva(dadosVisitantes.perfil.faixaEtaria, '#9333ea')"
        />
        <ChartCard
          title="Gênero"
          :option="donut(dadosVisitantes.perfil.genero)"
        />
        <ChartCard
          title="Estado civil"
          :option="donut(dadosVisitantes.perfil.estadoCivil)"
        />
        <ChartCard
          title="Renda familiar"
          :option="barProgressiva(dadosVisitantes.perfil.renda, '#16a34a')"
        />
        <ChartCard
          title="Escolaridade"
          :option="barProgressiva(dadosVisitantes.perfil.escolaridade, '#0d9488')"
        />
      </section>

      <!-- ABA 3: Turismo & Hospedagem -->
      <section v-if="abaAtiva === 'turismo'" class="space-y-6">
        <div class="bg-amber-50 border border-amber-200/80 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p class="text-sm font-semibold text-amber-900">Recorte de Turismo & Hospedagem</p>
            <p class="text-xs text-amber-800/80 mt-0.5">
              Dados calculados sobre os {{ dadosVisitantes.resumo.totalHospedados }} visitantes que se hospedaram na região.
            </p>
          </div>
          <div class="bg-white px-4 py-2 rounded-xl border border-amber-200 text-right">
            <p class="text-xs text-stone-500">Média por hospedagem</p>
            <p class="text-xl font-bold text-amber-700">
              {{ dadosVisitantes.turismo.mediaPessoasHospedadas }} pessoas
            </p>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ChartCard
            title="Hospedou-se na região durante o festival?"
            subtitle="Total geral de entrevistados (Sim x Não)"
            :option="donut(dadosVisitantes.turismo.hospedado)"
          />
          <ChartCard
            title="Tipo de hospedagem"
            subtitle="Apenas entre os visitantes hospedados"
            :option="donut(dadosVisitantes.turismo.tipoHospedagem)"
          />
          <ChartCard
            title="Local da hospedagem"
            :option="barRanking(dadosVisitantes.turismo.localHospedagem, '#0284c7')"
          />
          <ChartCard
            title="Quantidade de pessoas por hospedagem"
            subtitle="Ordem progressiva"
            :option="barProgressiva(dadosVisitantes.turismo.qtdPessoasHospedadas, '#0d9488')"
          />
          <ChartCard
            class="lg:col-span-2"
            title="Hotéis e pousadas mais citados"
            subtitle="Respostas informadas no campo de hospedagem"
            :option="barRanking(dadosVisitantes.turismo.principaisHoteis, '#d97706')"
          />
        </div>
      </section>

      <!-- ABA 4: Sugestões -->
      <section v-if="abaAtiva === 'sugestoes'" class="space-y-6">
        <div class="bg-emerald-50 border border-emerald-200/80 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p class="text-sm font-semibold text-emerald-900">Elogios & Satisfação Espontânea</p>
            <p class="text-xs text-emerald-800/80 mt-0.5">
              Visitantes que usaram o campo aberto apenas para elogiar ou declarar satisfação com o festival.
            </p>
          </div>
          <div class="bg-white px-4 py-2 rounded-xl border border-emerald-200 text-right">
            <p class="text-xs text-stone-500">Total de elogios</p>
            <p class="text-xl font-bold text-emerald-700">
              {{ dadosVisitantes.sugestoes.totalElogios }} respostas
            </p>
          </div>
        </div>

        <ChartCard
          title="Principais temas das sugestões de melhoria"
          subtitle="Agrupamento temático das respostas abertas (uma resposta pode citar mais de um tema)"
          :option="barRanking(dadosVisitantes.sugestoes.temas, '#d97706', 12)"
        />

        <div class="space-y-3">
          <p class="text-sm text-stone-500">
            Amostra de relatos coletados ({{ dadosVisitantes.sugestoes.amostra.length }} de
            <strong>{{ dadosVisitantes.sugestoes.totalValidas }}</strong>):
          </p>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <blockquote
              v-for="(texto, i) in dadosVisitantes.sugestoes.amostra"
              :key="i"
              class="bg-white p-4 rounded-xl border border-stone-200/80 text-sm text-stone-700 shadow-sm"
            >
              “{{ texto }}”
            </blockquote>
          </div>
        </div>
      </section>
    </main>

    <!-- RELATÓRIO DE EMPREENDEDORES -->
    <main v-else-if="publicoAtivo === 'empreendedores'" class="max-w-6xl mx-auto px-4 sm:px-6 pt-12">
      <div class="bg-white rounded-2xl border border-stone-200 p-8 text-center space-y-2">
        <h2 class="text-lg font-semibold text-stone-800">Relatório dos Empreendedores</h2>
        <p class="text-sm text-stone-500">
          EM BREVE!!!
        </p>
      </div>
    </main>
  </div>
</template>