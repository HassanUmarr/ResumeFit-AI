type Props = { label: string; value: number; max: number };

export default function ScoreCard({ label, value, max }: Props) {
  return (
    <div className="rounded-xl border p-3 bg-white">
      <div className="text-xs text-gray-500">{label}</div>
      <div className="text-lg font-semibold">
        {value}/{max}
      </div>
    </div>
  );
}
