import Link from "next/link";
import type { ChallengeListItem } from "@/types";

interface ChallengeCardProps {
  challenge: ChallengeListItem;
}

export default function ChallengeCard({ challenge }: ChallengeCardProps) {
  return (
    <Link
      href={`/challenges/${challenge.id}`}
      className="block p-6 bg-white rounded-lg border border-gray-200 hover:border-blue-500 hover:shadow-md transition-all duration-200"
    >
      <h2 className="text-xl font-semibold text-gray-900 mb-2">
        {challenge.title}
      </h2>
      <p className="text-sm text-blue-600 hover:text-blue-700 font-medium">
        Start Challenge →
      </p>
    </Link>
  );
}
