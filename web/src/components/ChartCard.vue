<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  title: String,
  subtitle: String,
  option: Object,
  height: { type: String, default: '320px' },
})

const chartRef = ref(null)
let chartInstance = null
let resizeObserver = null

const renderChart = () => {
  if (!chartRef.value || !props.option) return
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }
  chartInstance.setOption(props.option, true)
}

onMounted(() => {
  renderChart()
  resizeObserver = new ResizeObserver(() => chartInstance?.resize())
  if (chartRef.value) resizeObserver.observe(chartRef.value)
})

watch(() => props.option, renderChart, { deep: true })

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  chartInstance?.dispose()
})
</script>

<template>
  <div class="bg-white rounded-2xl p-6 shadow-sm border border-stone-200/80 flex flex-col">
    <div class="mb-4">
      <h3 class="text-base font-semibold text-stone-800">{{ title }}</h3>
      <p v-if="subtitle" class="text-xs text-stone-500 mt-0.5">{{ subtitle }}</p>
    </div>
    <div ref="chartRef" :style="{ height }" class="w-full"></div>
  </div>
</template>