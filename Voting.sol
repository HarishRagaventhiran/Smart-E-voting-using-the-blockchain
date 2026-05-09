// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Voting {
    // Structure to hold details of a single vote
    struct Vote {
        string registerNumber;
        string party;
        uint256 timestamp;
    }

    // Array to store all votes in order (acting as our chain)
    Vote[] public votes;

    // Mapping to track if a register number has already voted to prevent double voting
    mapping(string => bool) public hasVoted;

    // Mapping to keep track of total votes for each party
    mapping(string => uint256) public partyVotes;

    // Event emitted when a vote is successfully cast
    event VoteCasted(string registerNumber, string party, uint256 timestamp);

    // Function to cast a vote
    function vote(string memory _registerNumber, string memory _party) public {
        // Ensure the voter hasn't voted yet
        require(!hasVoted[_registerNumber], "This Register Number has already voted.");

        // Mark the register number as having voted
        hasVoted[_registerNumber] = true;

        // Increment the chosen party's vote count
        partyVotes[_party]++;

        // Add the vote to our "chain"
        votes.push(Vote({
            registerNumber: _registerNumber,
            party: _party,
            timestamp: block.timestamp
        }));

        // Emit an event to be logged on the blockchain
        emit VoteCasted(_registerNumber, _party, block.timestamp);
    }

    // Function to get the total number of votes cast
    function getTotalVotes() public view returns (uint256) {
        return votes.length;
    }

    // Function to get a specific vote's details by its index
    function getVote(uint256 index) public view returns (string memory registerNumber, string memory party, uint256 timestamp) {
        require(index < votes.length, "Index out of bounds.");
        Vote memory v = votes[index];
        return (v.registerNumber, v.party, v.timestamp);
    }

    // Function to get the current vote count for a specific party
    function getPartyVotes(string memory _party) public view returns (uint256) {
        return partyVotes[_party];
    }
}
