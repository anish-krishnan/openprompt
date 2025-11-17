import { getChallenges } from "@/lib/api";
import ChallengeCard from "@/components/ChallengeCard";

export default async function HomePage() {
  const challenges = await getChallenges();

  return (
    <div>
      <div className="mb-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">
          Challenges
        </h2>
        <p className="text-gray-600">
          Select a challenge to start practicing your prompt engineering skills
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {challenges.map((challenge) => (
          <ChallengeCard key={challenge.id} challenge={challenge} />
        ))}
      </div>

      {challenges.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-500">No challenges available yet.</p>
        </div>
      )}
    </div>
  );
}
