import NetworkScene from './NetworkScene'

export default function NetworkVisualization({ data }) {
  return (
    <div className="w-full h-full">
      <NetworkScene data={data} />
    </div>
  )
}

